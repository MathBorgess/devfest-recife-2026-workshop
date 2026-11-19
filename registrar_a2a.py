"""Register workshop attendees in one dedicated Cloudflare Access policy."""

import argparse
from collections import Counter
import getpass
import hmac
from http.client import HTTPException
import ipaddress
import json
import os
from pathlib import Path
import re
import signal
import socketserver
import stat
import sys
from threading import Lock
import time
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
import warnings


API_ROOT = "https://api.cloudflare.com/client/v4"
APP_NAME = "DevFest Recife A2A"
APP_DOMAIN = "devfest.mathai.com.br"
POLICY_NAME = "DevFest Autoinscrição"
MAX_MESSAGE = 4096
API_TIMEOUT = 3.5
API_RESPONSE_LIMIT = 1024 * 1024
RATE_WINDOW_SECONDS = 60
VALID_REQUESTS_PER_WINDOW = 96
INVALID_REQUESTS_PER_WINDOW = 128
INVALID_REQUESTS_PER_SOURCE = 32
ACCOUNT_ID = re.compile(r"[0-9a-f]{32}")
RESOURCE_ID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
ROOM_CODE = re.compile(r"[A-Za-z0-9-]{8,64}")
EMAIL_LOCAL = re.compile(r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]{1,64}")
DOMAIN_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
WRITABLE_FIELDS = (
    "name", "decision", "include", "exclude", "require", "session_duration",
    "approval_groups", "approval_required", "connection_rules", "isolation_required",
    "mfa_config", "purpose_justification_prompt", "purpose_justification_required",
)
METADATA_FIELDS = {
    "id", "uid", "account_id", "app_count", "created_at", "updated_at", "reusable",
    "policy_resolution_account_id",
}


class ApiUnavailable(Exception):
    """The provider did not return an authoritative response."""


class PolicyMismatch(Exception):
    """The application or policy differs from the approved scope."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class CloudflareAPI:
    def __init__(self, token):
        self.token = token
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def request(self, method, path, payload=None):
        data = json.dumps(payload, separators=(",", ":")).encode() if payload is not None else None
        request = Request(
            API_ROOT + path,
            method=method,
            data=data,
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
        )
        try:
            with self.opener.open(request, timeout=API_TIMEOUT) as response:
                raw = response.read(API_RESPONSE_LIMIT + 1)
            if len(raw) > API_RESPONSE_LIMIT:
                raise ApiUnavailable
            envelope = json.loads(raw)
        except (HTTPException, OSError, ValueError, RecursionError) as exc:
            raise ApiUnavailable from exc
        if not isinstance(envelope, dict) or envelope.get("success") is not True:
            raise ApiUnavailable
        return envelope.get("result")


def normalized_email(value):
    if not isinstance(value, str) or len(value) > 256 or not value.isascii():
        return None
    email = value.strip().lower()
    local, separator, domain = email.rpartition("@")
    if not separator or len(email) > 254 or not EMAIL_LOCAL.fullmatch(local):
        return None
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return None
    labels = domain.split(".")
    if len(labels) < 2 or not all(DOMAIN_LABEL.fullmatch(label) for label in labels):
        return None
    return email


def email_rule(email):
    return {"email": {"email": email}}


class CloudflarePolicy:
    def __init__(self, client, *, account_id, application_id, policy_id, login_method_id):
        ids = (application_id, policy_id, login_method_id)
        if not ACCOUNT_ID.fullmatch(account_id) or not all(RESOURCE_ID.fullmatch(value) for value in ids):
            raise ValueError("Identificadores do Cloudflare inválidos.")
        self.client = client
        self.account_id = account_id
        self.application_id = application_id
        self.policy_id = policy_id
        self.login_method_id = login_method_id
        self.app_path = f"/accounts/{account_id}/access/apps/{application_id}"
        self.policy_path = f"/accounts/{account_id}/access/policies/{policy_id}"

    def verify_application(self):
        app = self.client.request("GET", self.app_path)
        if not isinstance(app, dict):
            raise PolicyMismatch
        if (app.get("id") != self.application_id or app.get("name") != APP_NAME
                or app.get("type") != "self_hosted" or app.get("domain") != APP_DOMAIN):
            raise PolicyMismatch
        domains = app.get("self_hosted_domains")
        if domains is not None and (not isinstance(domains, list) or any(value != APP_DOMAIN for value in domains)):
            raise PolicyMismatch
        destinations = app.get("destinations")
        if destinations is not None and not isinstance(destinations, list):
            raise PolicyMismatch
        for destination in destinations or []:
            if (not isinstance(destination, dict) or destination.get("type") != "public"
                    or destination.get("uri") != APP_DOMAIN):
                raise PolicyMismatch
            if destination.get("overrides") not in (None, [], [{"behavior": "public", "path_pattern": "/entrar"}]):
                raise PolicyMismatch
        policies = app.get("policies")
        if policies is None:
            policies = self.client.request("GET", self.app_path + "/policies")
        if not isinstance(policies, list) or not any(
            item == self.policy_id or (isinstance(item, dict) and item.get("id") == self.policy_id)
            for item in policies
        ):
            raise PolicyMismatch

    def read(self):
        self.verify_application()
        rule = self.client.request("GET", self.policy_path)
        if not isinstance(rule, dict):
            raise PolicyMismatch
        if (rule.get("id") != self.policy_id or type(rule.get("app_count")) is not int or rule["app_count"] != 1
                or rule.get("account_id", self.account_id) != self.account_id
                or rule.get("reusable") is False or rule.get("name") != POLICY_NAME
                or rule.get("decision") != "allow"):
            raise PolicyMismatch
        if rule.get("require") != [{"login_method": {"id": self.login_method_id}}] or rule.get("exclude"):
            raise PolicyMismatch
        if set(rule) - set(WRITABLE_FIELDS) - METADATA_FIELDS:
            raise PolicyMismatch
        include = rule.get("include")
        if not isinstance(include, list) or not include:
            raise PolicyMismatch
        emails = {}
        for item in include:
            if not isinstance(item, dict) or not isinstance(item.get("email"), dict):
                raise PolicyMismatch
            value = item["email"].get("email")
            email = normalized_email(value)
            if email is None or item != email_rule(value) or email in emails:
                raise PolicyMismatch
            emails[email] = item
        body = {field: rule[field] for field in WRITABLE_FIELDS if rule.get(field) is not None}
        body["include"] = [emails[email] for email in sorted(emails)]
        return body

    def replace(self, body):
        self.client.request("PUT", self.policy_path, body)


class Registrar:
    def __init__(self, policy, code, duration, capacity, *, clock=time.monotonic):
        if not ROOM_CODE.fullmatch(code) or duration <= 0 or capacity <= 0:
            raise ValueError("Código da sala, duração ou capacidade inválidos.")
        self.policy = policy
        self.code = code.upper()
        self.clock = clock
        self.expected = policy.read()
        self.baseline_size = len(self.expected["include"])
        self.deadline = clock() + duration
        self.capacity = capacity
        self.lock = Lock()
        self.closed = False
        self.pending = None
        self.window_start = clock()
        self.valid_total = 0
        self.invalid_total = 0
        self.invalid_by_source = Counter()

    def is_open(self):
        return not self.closed and self.clock() < self.deadline

    def reset_rate_window(self):
        now = self.clock()
        if now - self.window_start >= RATE_WINDOW_SECONDS:
            self.window_start = now
            self.valid_total = 0
            self.invalid_total = 0
            self.invalid_by_source.clear()

    def is_rate_limited(self, source):
        return (self.invalid_total >= INVALID_REQUESTS_PER_WINDOW
                or self.invalid_by_source[source] >= INVALID_REQUESTS_PER_SOURCE)

    def refuse_invalid(self, source):
        if self.is_rate_limited(source):
            return "limited"
        self.invalid_total += 1
        self.invalid_by_source[source] += 1
        return "invalid"

    def reconcile(self):
        current = self.policy.read()
        if self.pending is not None and current == self.pending:
            self.expected = current
            self.pending = None
        elif current != self.expected:
            raise PolicyMismatch

    def register(self, request):
        with self.lock:
            if not self.is_open():
                return "closed"
            self.reset_rate_window()
            if not isinstance(request, dict) or set(request) != {"email", "code", "source"}:
                return self.refuse_invalid("unknown")
            raw_source = request["source"]
            source = "unknown"
            try:
                if isinstance(raw_source, str) and len(raw_source) <= 64:
                    source = str(ipaddress.ip_address(raw_source))
            except ValueError:
                pass
            if self.is_rate_limited(source):
                return "limited"
            email = normalized_email(request["email"])
            code = request["code"]
            if (email is None or not isinstance(code, str) or not ROOM_CODE.fullmatch(code)
                    or not hmac.compare_digest(self.code, code.upper())):
                return self.refuse_invalid(source)
            if self.valid_total >= VALID_REQUESTS_PER_WINDOW:
                return "limited"
            self.valid_total += 1
            try:
                self.reconcile()
                if not self.is_open():
                    return "closed"
                if any(normalized_email(item["email"]["email"]) == email for item in self.expected["include"]):
                    return "authorized"
                if self.pending is not None:
                    return "pending"
                if len(self.expected["include"]) - self.baseline_size >= self.capacity:
                    return "full"
                include = [*self.expected["include"], email_rule(email)]
                include.sort(key=lambda item: normalized_email(item["email"]["email"]))
                if not self.is_open():
                    return "closed"
                self.pending = {**self.expected, "include": include}
                try:
                    self.policy.replace(self.pending)
                except ApiUnavailable:
                    # The update may have completed before the connection failed.
                    pass
                self.reconcile()
                return "authorized" if self.pending is None else "pending"
            except ApiUnavailable:
                return "pending"
            except PolicyMismatch:
                self.closed = True
                return "closed"


class RegistrationHandler(socketserver.StreamRequestHandler):
    timeout = 2

    def handle(self):
        try:
            raw = self.rfile.readline(MAX_MESSAGE + 1)
            if not raw.endswith(b"\n") or len(raw) > MAX_MESSAGE:
                raise ValueError
            request = json.loads(raw)
        except (OSError, ValueError, RecursionError):
            request = None
        status = self.server.registrar.register(request)
        try:
            self.wfile.write(json.dumps({"status": status}).encode() + b"\n")
        except OSError:
            pass


class RegistrationServer(socketserver.UnixStreamServer):
    request_queue_size = 48


def serve(socket_path, registrar):
    path = Path(socket_path)
    parent = path.parent.stat()
    if parent.st_uid != os.geteuid() or parent.st_mode & 0o077:
        raise ValueError("Use uma pasta privada para o socket de cadastro.")
    previous_mask = os.umask(0o177)
    try:
        server = RegistrationServer(str(path), RegistrationHandler)
    finally:
        os.umask(previous_mask)
    bound = path.lstat()
    server.registrar = registrar
    server.timeout = 0.5
    stop = False

    def stop_server(_signal, _frame):
        nonlocal stop
        registrar.closed = True
        stop = True

    old_term = signal.signal(signal.SIGTERM, stop_server)
    old_int = signal.signal(signal.SIGINT, stop_server)
    try:
        with server:
            print("Cadastro iniciado.", flush=True)
            while not stop:
                server.handle_request()
    finally:
        signal.signal(signal.SIGTERM, old_term)
        signal.signal(signal.SIGINT, old_int)
        try:
            current = path.lstat()
            if stat.S_ISSOCK(current.st_mode) and os.path.samestat(bound, current):
                path.unlink()
        except FileNotFoundError:
            pass


def read_secret(prompt):
    if sys.stdin.isatty():
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            value = getpass.getpass(prompt)
    else:
        value = sys.stdin.readline(4097).rstrip("\r\n")
    if not value or len(value) > 4096 or any(not 33 <= ord(char) <= 126 for char in value):
        raise ValueError("Credencial ou código ausente ou inválido.")
    return value


def main():
    parser = argparse.ArgumentParser(description="Cadastro local na regra temporária do DevFest")
    parser.add_argument("--socket", required=True)
    parser.add_argument("--account-id", required=True)
    parser.add_argument("--application-id", required=True)
    parser.add_argument("--policy-id", required=True)
    parser.add_argument("--login-method-id", required=True)
    parser.add_argument("--duration", required=True, type=int)
    parser.add_argument("--capacity", required=True, type=int)
    args = parser.parse_args()
    try:
        client = CloudflareAPI(read_secret("Token administrativo do Access: "))
        code = read_secret("Código da sala: ")
        policy = CloudflarePolicy(
            client, account_id=args.account_id, application_id=args.application_id,
            policy_id=args.policy_id, login_method_id=args.login_method_id,
        )
        registrar = Registrar(policy, code, args.duration, args.capacity)
        serve(args.socket, registrar)
    except PolicyMismatch:
        parser.exit(1, "Aplicação ou política fora do escopo aprovado para o DevFest.\n")
    except ApiUnavailable:
        parser.exit(1, "O Cloudflare não confirmou a configuração do cadastro.\n")
    except (OSError, ValueError, EOFError, getpass.GetPassWarning, KeyboardInterrupt):
        parser.exit(1, "Não foi possível iniciar o cadastro. Confira caminho, IDs, prazo, vagas e credenciais.\n")


if __name__ == "__main__":
    main()
