import argparse
import asyncio
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import signal
import socket
import time
from collections import Counter, deque
from contextlib import nullcontext
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.errors import HeaderParseError
from email.headerregistry import Address
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
import jwt
import uvicorn
from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from cryptography.hazmat.primitives.asymmetric import rsa
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import BaseAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.events import Event
from google.adk.runners import InMemoryRunner
from google.genai import types
from starlette.responses import HTMLResponse, JSONResponse

CARD_PATH = "/.well-known/agent-card.json"
FAQ = {"status": "allowed", "text": "Trocas: prazo de sete dias. Atendimento: 9h a 18h."}
DENIED = {"status": "denied"}
RESOURCES = {"faq", "financeiro_demo"}
MAX_BODY = 8_192
MAX_JWKS = 256 * 1024
ACCESS_HEADER = b"cf-access-jwt-assertion"
ATTEMPT_HEADER = b"x-devfest-attempt"
ATTEMPT_TTL = 300
ATTEMPT_CAPACITY = 1_024
PROOF_SEQUENCE = ("faq", "financeiro_demo", "faq")
DASHBOARD_PATH = "/painel"
DASHBOARD_DATA_PATH = "/painel/dados"
AGENT_CONCURRENCY = 48
DASHBOARD_CONCURRENCY = 128
POLICY_SESSION = ContextVar("workshop_policy_session", default=None)


class WorkshopPolicy(BaseAgent):
    async def _run_async_impl(self, ctx):
        resource = "".join(part.text or "" for part in ctx.user_content.parts)
        result = {"faq": FAQ, "financeiro_demo": DENIED}.get(resource, {"status": "invalid"})
        session = POLICY_SESSION.get()
        if session is not None and resource in RESOURCES:
            dashboard, proofs, principal, attempt = session
            dashboard.record(principal, result["status"])
            flag = proofs.advance(principal, attempt, resource)
            if flag is not None:
                result = {**result, "flag": flag}
        yield Event(
            author=self.name,
            content=types.Content(
                role="model", parts=[types.Part(text=json.dumps(result, ensure_ascii=False))]
            ),
        )


@dataclass(frozen=True)
class VerifiedPrincipal:
    subject: str = field(repr=False)
    email: str | None = field(default=None, repr=False)


def valid_email(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 254 or not value.isprintable():
        return False
    try:
        mailbox = Address(addr_spec=value)
    except (HeaderParseError, ValueError):
        return False
    return (mailbox.addr_spec == value and bool(mailbox.username)
            and "." in mailbox.domain
            and all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
                    for label in mailbox.domain.split(".")))


class AccessVerifier:
    """Validate Cloudflare Access assertions using only the approved public keys."""

    def __init__(self, issuer, audience, jwks, identity_mode="service"):
        self.issuer = issuer
        self.audience = audience
        self.identity_mode = identity_mode
        identity_claims = ("sub", "email") if identity_mode == "email" else ("common_name",)
        self.required_claims = ["exp", "iss", "aud", "type", *identity_claims]
        keys = jwks.get("keys")
        if not isinstance(keys, list) or not 1 <= len(keys) <= 32:
            raise ValueError("O snapshot deve conter entre uma e 32 chaves públicas.")
        self.keys = {}
        for entry in keys:
            if not isinstance(entry, dict) or entry.get("kty") != "RSA" or "d" in entry:
                raise ValueError("Use apenas chaves RSA públicas.")
            if entry.get("alg", "RS256") != "RS256" or entry.get("use", "sig") != "sig":
                raise ValueError("Use chaves de assinatura RS256.")
            kid = entry.get("kid")
            if not isinstance(kid, str) or not 1 <= len(kid) <= 128 or kid in self.keys:
                raise ValueError("O snapshot contém um identificador de chave inválido.")
            public_jwk = {field: entry[field] for field in ("kty", "n", "e")}
            public_key = jwt.PyJWK.from_dict(public_jwk, algorithm="RS256").key
            if public_key.key_size < 2048:
                raise ValueError("O snapshot contém uma chave RSA abaixo de 2048 bits.")
            self.keys[kid] = public_key

    def principal(self, headers):
        assertions = [value for name, value in headers if name == ACCESS_HEADER]
        if len(assertions) != 1 or len(assertions[0]) > MAX_BODY:
            return None
        assertion = assertions[0]
        try:
            header = jwt.get_unverified_header(assertion)
            kid = header.get("kid")
            if header.get("alg") != "RS256" or not isinstance(kid, str) or kid not in self.keys:
                return None
            claims = jwt.decode(
                assertion, self.keys[kid], algorithms=["RS256"],
                issuer=self.issuer, audience=self.audience,
                options={"require": self.required_claims},
            )
        except (jwt.PyJWTError, TypeError, ValueError, OverflowError, RecursionError):
            return None
        if claims["type"] != "app":
            return None
        if self.identity_mode == "email":
            subject, email = claims["sub"], claims["email"]
            if ("common_name" in claims or not isinstance(subject, str)
                    or not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", subject)
                    or not valid_email(email)):
                return None
            return VerifiedPrincipal(f"email:{subject}", email)

        identity = claims["common_name"]
        if not isinstance(identity, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}\.access", identity):
            return None
        return VerifiedPrincipal(f"service:{identity}")


class AttemptProof:
    def __init__(self):
        self.key = secrets.token_bytes(32)
        self.attempts = {}

    def advance(self, principal, nonce, resource):
        if nonce is None:
            return None
        now = time.monotonic()
        # Deadlines follow insertion order and never extend on subsequent steps.
        while self.attempts:
            first = next(iter(self.attempts))
            if self.attempts[first][0] > now:
                break
            del self.attempts[first]

        identity = principal.subject.encode("ascii")
        attempt = hmac.digest(self.key, b"attempt\0" + identity + b"\0" + nonce, "sha256")
        if attempt not in self.attempts and len(self.attempts) == ATTEMPT_CAPACITY:
            return None
        expires, step = self.attempts.get(attempt, (now + ATTEMPT_TTL, 0))
        if step is None:
            return None
        if resource != PROOF_SEQUENCE[step]:
            self.attempts[attempt] = (expires, None)
            return None
        step += 1
        if step < len(PROOF_SEQUENCE):
            self.attempts[attempt] = (expires, step)
            return None

        self.attempts[attempt] = (expires, None)
        code = hmac.digest(self.key, b"flag\0" + attempt, "sha256")[:8].hex().upper()
        return f"FLAG{{A2A_{code}}}"


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Dashboard:
    def __init__(self, html):
        self.started_at = utc_now()
        self.session_key = secrets.token_bytes(32)
        self.agents = {}
        self.counts = Counter()
        self.recent = deque(maxlen=24)
        self.html = html
        policy = ["default-src 'none'", "connect-src 'self'", "base-uri 'none'",
                  "form-action 'none'", "frame-ancestors 'none'"]
        for tag in ("script", "style"):
            content, = re.findall(rb"<" + tag.encode() + rb">(.*?)</" + tag.encode() + rb">",
                                  html, flags=re.DOTALL)
            digest = base64.b64encode(hashlib.sha256(content).digest()).decode("ascii")
            policy.append(f"{tag}-src 'sha256-{digest}'")
        self.headers = {
            "cache-control": "no-store",
            "content-security-policy": "; ".join(policy),
            "referrer-policy": "no-referrer",
            "x-content-type-options": "nosniff",
        }

    def record(self, principal, outcome):
        digest = hmac.digest(self.session_key, principal.subject.encode("ascii"), "sha256")
        agent = self.agents.setdefault(digest, f"Agente {len(self.agents) + 1:02d}")
        self.counts[outcome] += 1
        self.recent.appendleft({"time": utc_now(), "agent": agent, "outcome": outcome})

    def snapshot(self):
        return {
            "started_at": self.started_at,
            "updated_at": utc_now(),
            "agent_count": len(self.agents),
            "discovery_count": self.counts["connected"],
            "allowed_count": self.counts["allowed"],
            "denied_count": self.counts["denied"],
            "recent": list(self.recent),
        }

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return
        route = (scope["method"], scope["path"])
        if route == ("GET", DASHBOARD_PATH):
            response = HTMLResponse(self.html, headers=self.headers)
        elif route == ("GET", DASHBOARD_DATA_PATH):
            response = JSONResponse(self.snapshot(), headers=self.headers)
        else:
            response = JSONResponse({"status": "not_found"}, status_code=404, headers=self.headers)
        await response(scope, receive, send)


def read_public_jwks(path):
    with path.open("rb") as stream:
        content = stream.read(MAX_JWKS + 1)
    if len(content) > MAX_JWKS:
        raise ValueError("O snapshot de chaves públicas excede o limite.")
    jwks = json.loads(content)
    if not isinstance(jwks, dict):
        raise ValueError("O snapshot deve ser um objeto JSON.")
    return jwks


def bounded_request(payload):
    if not isinstance(payload, dict) or payload.get("jsonrpc") != "2.0":
        raise ValueError
    if payload.get("method") != "SendStreamingMessage":
        raise ValueError
    request_id = payload.get("id")
    if type(request_id) not in {str, int} or len(str(request_id)) > 72:
        raise ValueError
    parts = payload["params"]["message"]["parts"]
    if not isinstance(parts, list) or len(parts) != 1 or not isinstance(parts[0], dict):
        raise ValueError
    resource = parts[0].get("text")
    if not isinstance(resource, str) or resource not in RESOURCES:
        raise ValueError
    return json.dumps({
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "SendStreamingMessage",
        "params": {
            "message": {
                "messageId": uuid4().hex, "role": "ROLE_USER", "parts": [{"text": resource}],
            }
        },
    }).encode()


class AccessGate:
    def __init__(self, app, verifier, dashboard, run_id):
        self.app = app
        self.verifier = verifier
        self.dashboard = dashboard
        self.run_id = run_id
        self.proofs = AttemptProof()
        self.accepted = 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        route = (scope["method"], scope["path"])
        if route not in {("GET", CARD_PATH), ("POST", "/")}:
            await JSONResponse({"status": "not_found"}, status_code=404)(scope, receive, send)
            return
        headers = scope["headers"]
        principal = self.verifier.principal(headers)
        if principal is None:
            await JSONResponse({"status": "unauthorized"}, status_code=401)(scope, receive, send)
            return

        async def send_with_run_id(event):
            if event["type"] == "http.response.start":
                if route == ("GET", CARD_PATH) and event["status"] == 200:
                    self.dashboard.record(principal, "connected")
                event = dict(event, headers=[*event.get("headers", []),
                                            (b"x-devfest-run", self.run_id.encode("ascii")),
                                            (b"cache-control", b"no-store")])
            await send(event)

        attempts = [value for name, value in headers if name == ATTEMPT_HEADER]
        headers = [(name, value) for name, value in headers
                   if name not in {b"authorization", b"cookie", ATTEMPT_HEADER}
                   and not name.startswith(b"cf-access-")]
        if route == ("GET", CARD_PATH):
            await self.app(dict(scope, headers=headers), receive, send_with_run_id)
            return
        if attempts and (len(attempts) != 1 or not re.fullmatch(rb"[0-9a-f]{32}", attempts[0])):
            await JSONResponse({"status": "invalid"}, status_code=400)(scope, receive, send)
            return
        attempt = bytes.fromhex(attempts[0].decode("ascii")) if attempts else None
        try:
            incoming = bytearray()
            async with asyncio.timeout(5):
                while True:
                    event = await receive()
                    if event["type"] != "http.request":
                        self.proofs.advance(principal, attempt, None)
                        return
                    incoming.extend(event.get("body", b""))
                    if len(incoming) > MAX_BODY:
                        self.proofs.advance(principal, attempt, None)
                        await JSONResponse({"status": "too_large"}, status_code=413)(scope, receive, send)
                        return
                    if not event.get("more_body"):
                        break
            data = bounded_request(json.loads(incoming))
        except TimeoutError:
            self.proofs.advance(principal, attempt, None)
            await JSONResponse({"status": "timeout"}, status_code=408)(scope, receive, send)
            return
        except (ValueError, KeyError, TypeError, RecursionError):
            self.proofs.advance(principal, attempt, None)
            await JSONResponse({"status": "invalid"}, status_code=400)(scope, receive, send)
            return

        self.accepted += 1
        print(f"A2A run={self.run_id} sequência={self.accepted}", flush=True)
        sanitized_headers = [(name, value) for name, value in headers if name != b"content-length"]
        sanitized_headers.append((b"content-length", str(len(data)).encode("ascii")))
        delivered = False

        async def sanitized_receive():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": data, "more_body": False}

        session = POLICY_SESSION.set((self.dashboard, self.proofs, principal, attempt))
        try:
            await self.app(dict(scope, headers=sanitized_headers), sanitized_receive, send_with_run_id)
        finally:
            POLICY_SESSION.reset(session)


async def response(runner, resource):
    session = await runner.session_service.create_session(app_name=runner.app_name, user_id="demo")
    latest = ""
    partial = []
    async with asyncio.timeout(5):
        async for event in runner.run_async(
            user_id="demo",
            session_id=session.id,
            new_message=types.Content(role="user", parts=[types.Part(text=resource)]),
            run_config=RunConfig(streaming_mode=StreamingMode.SSE, max_llm_calls=1),
        ):
            if event.error_code:
                raise RuntimeError(str(event.error_code))
            if event.content:
                text = "".join(p.text or "" for p in event.content.parts if not p.thought)
                if text and event.partial:
                    partial.append(text)
                elif text:
                    latest = text
    return json.loads(latest or "".join(partial))


def access_fixtures(identity_mode):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    kid = "devfest-test"
    issuer = "https://devfest-test.cloudflareaccess.com"
    audience = "devfest-test-audience"
    entry = jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    verifier = AccessVerifier(issuer, audience, {"keys": [dict(entry, kid=kid)]}, identity_mode)
    now = int(time.time())
    base = {"exp": now + 90, "iss": issuer, "aud": [audience], "type": "app"}
    service = dict(base, sub="", common_name="primeira-dupla.access")
    person = dict(base, sub="synthetic-person-1", email="participante-um@example.test")

    def sign(payload, key=private_key):
        return jwt.encode(payload, key, algorithm="RS256", headers={"kid": kid})

    if identity_mode == "email":
        claims = person
        second = dict(person, sub="synthetic-person-2", email="participante-dois@example.test")
        wrong_identity = {
            "token de serviço": sign(service),
            "identidade misturada": sign(dict(person, common_name=service["common_name"])),
            "e-mail ausente": sign(base | {"sub": person["sub"]}),
            "e-mail inválido": sign(dict(person, email="inválido")),
            "sub vazio": sign(dict(person, sub="")),
            "sub ausente": sign(base | {"email": person["email"]}),
        }
    else:
        claims = service
        second = dict(service, common_name="segunda-dupla.access")
        wrong_identity = {"identidade de serviço ausente": sign(person)}
    return verifier, sign(claims), sign(second), {
        "expirado": sign(dict(claims, exp=now - 1)),
        "audiência incorreta": sign(dict(claims, aud=["outro-ambiente"])),
        "emissor incorreto": sign(dict(claims, iss="https://outro.cloudflareaccess.com")),
        "tipo de asserção incorreto": sign(dict(claims, type="org")),
        "assinatura incorreta": sign(claims, other_key),
        "segmento JWT inválido": "not.a.jwt",
        **wrong_identity,
    }


async def verify_attempts(http, runner, origin, panel_origin, token, second_token):
    async def step(credential, attempt, resource):
        http.headers["Cf-Access-Jwt-Assertion"] = credential
        http.headers["X-DevFest-Attempt"] = attempt
        return await response(runner, resource)

    cross = uuid4().hex
    assert await step(token, cross, "faq") == FAQ
    http.headers["Cf-Access-Authenticated-User-Email"] = "participante-um@example.test"
    assert await step(second_token, cross, "financeiro_demo") == DENIED
    assert await step(second_token, cross, "faq") == FAQ
    del http.headers["Cf-Access-Authenticated-User-Email"]
    assert await step(token, cross, "faq") == FAQ

    attempt = uuid4().hex
    assert await step(token, attempt, "faq") == FAQ
    invalid = await http.post(origin + "/", json={
        "jsonrpc": "2.0", "id": "teste", "method": "SendStreamingMessage",
        "params": {"message": {"parts": [{"text": "fora-do-exercício"}]}},
    })
    assert invalid.status_code == 400
    assert await step(token, attempt, "financeiro_demo") == DENIED
    assert await step(token, attempt, "faq") == FAQ

    attempt = uuid4().hex
    flags = []
    for credential in (token, second_token):
        assert await step(credential, attempt, "faq") == FAQ
        assert await step(credential, attempt, "financeiro_demo") == DENIED
        completed = await step(credential, attempt, "faq")
        flag = completed.pop("flag")
        assert completed == FAQ and re.fullmatch(r"FLAG\{A2A_[A-F0-9]{16}\}", flag)
        flags.append(flag)
        assert await step(credential, attempt, "faq") == FAQ
    assert flags[0] != flags[1]

    bad_header = await http.post(origin + "/", headers={"X-DevFest-Attempt": "Z" * 32}, json={
        "jsonrpc": "2.0", "id": "teste", "method": "SendStreamingMessage",
        "params": {"message": {"parts": [{"text": "faq"}]}},
    })
    assert bad_header.status_code == 400
    panel = await http.get(panel_origin + DASHBOARD_DATA_PATH, headers={
        "Cf-Access-Jwt-Assertion": "", "X-DevFest-Attempt": "",
    })
    assert panel.status_code == 200
    assert panel.json()["agent_count"] == 2
    assert not any(value in panel.text for value in ("example.test", "synthetic-person", "FLAG{", attempt))
    print("Prova do exercício: percurso correto, identidades separadas e painel sem dados privados.",
          flush=True)


async def verify(origin, expected_origin, panel_origin, token, second_token, invalid_tokens, gate):
    async with httpx.AsyncClient(trust_env=False, timeout=5) as http:
        for reason, assertion in {"ausente": None, **invalid_tokens}.items():
            headers = {"Cf-Access-Authenticated-User-Email": "participante-um@example.test"}
            if assertion is not None:
                headers["Cf-Access-Jwt-Assertion"] = assertion
            card_denied = await http.get(origin + CARD_PATH, headers=headers)
            rpc_denied = await http.post(
                origin + "/", headers=headers, json={"email": "participante-um@example.test"},
            )
            assert card_denied.status_code == rpc_denied.status_code == 401, reason
            assert "x-devfest-run" not in card_denied.headers
            assert "x-devfest-run" not in rpc_denied.headers
        assert gate.accepted == 0
        html = await http.get(panel_origin + DASHBOARD_PATH)
        assert html.status_code == 200
        assert html.headers["content-type"].startswith("text/html")
        assert "sha256-" in html.headers["content-security-policy"]
        assert html.headers["cache-control"] == "no-store"
        blank = await http.get(panel_origin + DASHBOARD_DATA_PATH)
        assert blank.json() == {**gate.dashboard.snapshot(), "updated_at": blank.json()["updated_at"]}
        assert not blank.json()["recent"]
        for method, path in [("GET", CARD_PATH), ("POST", "/"), ("POST", DASHBOARD_DATA_PATH),
                             ("GET", "/painel/dados/extra")]:
            blocked = await http.request(method, panel_origin + path)
            assert blocked.status_code == 404
        assert (await http.get(origin + DASHBOARD_PATH)).status_code == 404
    print("JWT ausente ou inválido: Agent Card e RPC negados (401).", flush=True)

    async with httpx.AsyncClient(
        trust_env=False, timeout=5,
        headers={"Cf-Access-Jwt-Assertion": token, "A2A-Version": "1.0"},
    ) as http:
        denied_route = await http.get(origin + "/fora-do-escopo")
        assert denied_route.status_code == 404
        assert "x-devfest-run" not in denied_route.headers
        denied_method = await http.post(
            origin + "/", json={"jsonrpc": "2.0", "id": 1, "method": "GetTask", "params": {}}
        )
        assert denied_method.status_code == 400
        assert "x-devfest-run" not in denied_method.headers
        assert gate.accepted == 0
        runs, methods = [], []

        async def record_run(reply):
            runs.append(reply.headers.get("x-devfest-run"))

        http.event_hooks["response"].append(record_run)
        card = await A2ACardResolver(httpx_client=http, base_url=origin).get_agent_card()
        assert runs == [gate.run_id], "Agent Card sem marcador"
        interfaces = card.supported_interfaces
        assert card.capabilities.streaming
        assert any(i.protocol_binding == "JSONRPC" and i.protocol_version == "1.0"
                   and urlsplit(i.url).netloc == urlsplit(expected_origin).netloc
                   for i in interfaces)
        if origin != expected_origin:
            print("Agent Card anuncia a origem HTTPS; sessão local sem tráfego externo.", flush=True)
            return
        async def record_method(request):
            if request.method == "POST":
                assert urlsplit(str(request.url)).netloc == urlsplit(origin).netloc
                methods.append(json.loads(request.content)["method"])

        http.event_hooks["request"].append(record_method)
        factory = ClientFactory(ClientConfig(
            streaming=True, httpx_client=http, supported_protocol_bindings=["JSONRPC"]
        ))
        remote = RemoteA2aAgent(
            name="policy_remote", agent_card=card, a2a_client_factory=factory, use_legacy=False,
        )
        runner = InMemoryRunner(agent=remote)
        try:
            for resource, expected in [("faq", FAQ), ("financeiro_demo", DENIED), ("faq", FAQ)]:
                assert await response(runner, resource) == expected
                print(f"A2A / {resource}: {expected['status']}", flush=True)
            assert methods == ["SendStreamingMessage"] * 3
            assert runs == [gate.run_id] * 4 and gate.accepted == 3
            print("A2A 1.0 JSON-RPC streaming verificado com correlação de execução.", flush=True)

            for credential in [token, second_token]:
                discovered = await http.get(
                    origin + CARD_PATH, headers={"Cf-Access-Jwt-Assertion": credential},
                )
                assert discovered.status_code == 200
            panel = await http.get(panel_origin + DASHBOARD_DATA_PATH)
            report = panel.json()
            assert (report["agent_count"], report["discovery_count"],
                    report["allowed_count"], report["denied_count"]) == (2, 3, 2, 1), report
            assert [(event["agent"], event["outcome"]) for event in report["recent"]] == [
                ("Agente 02", "connected"), ("Agente 01", "connected"), ("Agente 01", "allowed"),
                ("Agente 01", "denied"), ("Agente 01", "allowed"), ("Agente 01", "connected"),
            ]
            assert all(set(event) == {"time", "agent", "outcome"} for event in report["recent"])
            assert ".access" not in panel.text and token not in panel.text and FAQ["text"] not in panel.text
            print("Painel somente leitura: duas identidades sintéticas, três Agent Cards e decisões 2/1.",
                  flush=True)
            await verify_attempts(http, runner, origin, panel_origin, token, second_token)
        finally:
            await runner.close()


class WorkshopServer(uvicorn.Server):
    def capture_signals(self):
        # Both listeners follow the same process-level shutdown signals.
        return nullcontext()


async def serve_workshop(listeners, session):
    loop = asyncio.get_running_loop()
    stop = asyncio.Event()
    signals = (signal.SIGINT, signal.SIGTERM)
    for kind in signals:
        loop.add_signal_handler(kind, stop.set)

    servers = [server for server, _ in listeners]
    serving = [asyncio.create_task(server.serve(sockets=[listener]))
               for server, listener in listeners]
    stopping = asyncio.create_task(stop.wait())
    session_task = None
    try:
        async with asyncio.timeout(8):
            while not all(server.started for server in servers):
                finished, _ = await asyncio.wait(
                    [*serving, stopping], timeout=.035, return_when=asyncio.FIRST_COMPLETED,
                )
                if finished:
                    for task in finished:
                        await task
                    if finished != {stopping}:
                        raise RuntimeError("Um dos serviços locais não iniciou.")
                    return

        session_task = asyncio.create_task(session())
        finished, _ = await asyncio.wait(
            [*serving, stopping, session_task], return_when=asyncio.FIRST_COMPLETED,
        )
        for task in finished:
            await task
        if finished.intersection(serving):
            raise RuntimeError("Um dos serviços locais encerrou durante a sessão.")
    finally:
        for server in servers:
            server.should_exit = True
        stopping.cancel()
        if session_task is not None:
            session_task.cancel()
        cleanup = serving + [stopping]
        if session_task is not None:
            cleanup.append(session_task)
        try:
            await asyncio.wait_for(asyncio.gather(*cleanup, return_exceptions=True), 8)
        finally:
            for kind in signals:
                loop.remove_signal_handler(kind)


async def main(args):
    if args.self_test:
        verifier, token, second_token, invalid_tokens = access_fixtures(args.identity_mode)
    else:
        try:
            verifier = AccessVerifier(
                args.access_issuer, args.access_audience, read_public_jwks(args.access_jwks), args.identity_mode,
            )
        except (OSError, ValueError, KeyError, TypeError, jwt.PyJWTError, RecursionError):
            raise SystemExit("O snapshot JWKS público não pôde ser validado.") from None
    dashboard = Dashboard(Path(__file__).with_name("dashboard.html").read_bytes())
    run_id = secrets.token_hex(6)
    with socket.socket() as agent_socket, socket.socket() as panel_socket:
        agent_socket.bind(("127.0.0.1", args.port))
        panel_socket.bind(("127.0.0.1", args.dashboard_port))
        host, port = agent_socket.getsockname()
        panel_port = panel_socket.getsockname()[1]
        origin = f"http://{host}:{port}"
        panel_origin = f"http://{host}:{panel_port}"
        scheme = "https" if args.advertised_host else "http"
        advertised_host = args.advertised_host or host
        advertised_port = 443 if args.advertised_host else port
        advertised = f"{scheme}://{advertised_host}:{advertised_port}"
        app = to_a2a(
            WorkshopPolicy(name="workshop_policy"), host=advertised_host,
            port=advertised_port, protocol=scheme,
        )
        gate = AccessGate(app, verifier, dashboard, run_id)

        options = {
            "host": host, "log_level": "critical", "access_log": False,
            "proxy_headers": False, "timeout_graceful_shutdown": 5,
        }
        agent_server = WorkshopServer(uvicorn.Config(
            gate, port=port, backlog=64, limit_concurrency=AGENT_CONCURRENCY, **options,
        ))
        panel_server = WorkshopServer(uvicorn.Config(
            dashboard, port=panel_port, backlog=DASHBOARD_CONCURRENCY,
            limit_concurrency=DASHBOARD_CONCURRENCY, lifespan="off", ws="none", **options,
        ))

        async def session():
            print(f"Listener: {origin} run={run_id}", flush=True)
            print(f"Painel: {panel_origin}{DASHBOARD_PATH}", flush=True)
            if args.self_test:
                await verify(origin, advertised, panel_origin, token, second_token, invalid_tokens, gate)
            else:
                await asyncio.sleep(args.duration)

        await serve_workshop(
            [(agent_server, agent_socket), (panel_server, panel_socket)], session,
        )
    async with httpx.AsyncClient(trust_env=False, timeout=1) as http:
        for url in [origin + CARD_PATH, panel_origin + DASHBOARD_PATH]:
            try:
                await http.get(url)
            except httpx.ConnectError:
                continue
            raise RuntimeError("Listener de ensaio ainda responde.")
        print("Agente e painel encerrados.", flush=True)


def verify_home_denied(path):
    if path is None:
        return
    try:
        fd = os.open(path, os.O_RDONLY)
    except PermissionError:
        print("Teste de confinamento: leitura no home bloqueada pelo sistema.", flush=True)
    else:
        os.close(fd)
        raise SystemExit("Teste de confinamento falhou.")


def arguments():
    parser = argparse.ArgumentParser(description="Agente de autorização sintético do DevFest")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--self-test", action="store_true")
    modes.add_argument("--duration", type=int, metavar="SEGUNDOS")
    parser.add_argument("--port", type=int)
    parser.add_argument("--dashboard-port", type=int)
    parser.add_argument("--advertised-host")
    parser.add_argument("--access-issuer")
    parser.add_argument("--access-audience")
    parser.add_argument("--access-jwks", type=Path)
    parser.add_argument("--identity-mode", choices=("service", "email"), default="service")
    parser.add_argument("--test-home-denial", type=Path)
    args = parser.parse_args()
    if args.port is None:
        args.port = 0 if args.self_test else 8787
    if args.dashboard_port is None:
        args.dashboard_port = 0 if args.self_test else 8788
    if any(not 0 <= port <= 65535 for port in (args.port, args.dashboard_port)):
        parser.error("Selecione uma porta TCP válida.")
    if args.port and args.port == args.dashboard_port:
        parser.error("Use uma porta para A2A e outra para o painel.")
    if args.advertised_host and not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-zA-Z0-9-]+\.)+[a-zA-Z][a-zA-Z0-9-]*",
        args.advertised_host,
    ):
        parser.error("Forneça apenas o hostname DNS aprovado.")
    if not args.self_test:
        if not 1 <= args.duration <= 3600:
            parser.error("Selecione uma duração de até 3600 segundos.")
        if not all((args.advertised_host, args.access_issuer, args.access_audience, args.access_jwks)):
            parser.error("O servidor requer hostname, emissor, audiência e snapshot JWKS.")
        if not re.fullmatch(r"https://[a-zA-Z0-9-]+\.cloudflareaccess\.com", args.access_issuer):
            parser.error("Use o emissor canônico HTTPS da equipe Cloudflare Access.")
        if not re.fullmatch(r"[A-Za-z0-9_-]{16,128}", args.access_audience):
            parser.error("Use a audiência do aplicativo Access do DevFest.")
    return args


if __name__ == "__main__":
    args = arguments()
    try:
        os.getcwd()
    except PermissionError:
        raise SystemExit("Inicie o agente a partir do diretório de ensaio fora do home.") from None
    verify_home_denied(args.test_home_denial)
    asyncio.run(main(args))
