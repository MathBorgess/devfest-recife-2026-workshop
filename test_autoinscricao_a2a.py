"""Defensive acceptance checks with a simulated Cloudflare control plane."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import http.client
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.parse import urlencode

from registrar_a2a import ApiUnavailable, CloudflarePolicy, Registrar, serve


ACCOUNT = "6" * 32
APP = "10000000-0000-4000-8000-000000000001"
POLICY = "20000000-0000-4000-8000-000000000002"
OTP = "30000000-0000-4000-8000-000000000003"
OTHER = "40000000-0000-4000-8000-000000000004"
APP_PATH = f"/accounts/{ACCOUNT}/access/apps/{APP}"
POLICY_PATH = f"/accounts/{ACCOUNT}/access/policies/{POLICY}"
SEED = "seed@example.invalid"
FIRST = "primeira@example.test"
SECOND = "segunda@example.test"
ROOM_CODE = "local-test-room-42"


def email_rule(address):
    return {"email": {"email": address}}


def request_data(email=FIRST, code=ROOM_CODE, source="192.0.2.42"):
    return {"email": email, "code": code, "source": source}


class FakeCloudflare:
    def __init__(self):
        self.application = {
            "id": APP,
            "name": "DevFest Recife A2A",
            "type": "self_hosted",
            "domain": "devfest.mathai.com.br",
            "policies": [{"id": POLICY}],
        }
        self.policy = {
            "id": POLICY,
            "uid": POLICY,
            "account_id": ACCOUNT,
            "app_count": 1,
            "name": "DevFest Autoinscrição",
            "decision": "allow",
            "include": [email_rule(SEED)],
            "exclude": [],
            "require": [{"login_method": {"id": OTP}}],
            "session_duration": "15m",
        }
        self.calls = []
        self.lose_next_write_reply = False
        self.defer_next_write = False
        self.deferred_write = None
        self.put_gate = None
        self.lock = threading.Lock()

    def request(self, method, path, payload=None):
        with self.lock:
            self.calls.append((method, path, deepcopy(payload)))
            if (method, path) == ("GET", APP_PATH):
                return deepcopy(self.application)
            if (method, path) == ("GET", POLICY_PATH):
                return deepcopy(self.policy)
            if (method, path) != ("PUT", POLICY_PATH):
                raise AssertionError(f"Unexpected control-plane request: {method} {path}")
            gate = self.put_gate
            self.put_gate = None

        if gate is not None:
            entered, release = gate
            entered.set()
            if not release.wait(3):
                raise AssertionError("Concurrency test failed to release the first write")

        with self.lock:
            if self.defer_next_write:
                self.defer_next_write = False
                self.deferred_write = deepcopy(payload)
                raise ApiUnavailable("Simulated timeout before the write was observable")
            self.policy.update(deepcopy(payload))
            if self.lose_next_write_reply:
                self.lose_next_write_reply = False
                raise ApiUnavailable("Simulated timeout after the write was applied")
            return deepcopy(self.policy)

    @property
    def writes(self):
        return [(path, payload) for method, path, payload in self.calls if method == "PUT"]


def make_registrar(api, capacity=2, *, clock=time.monotonic, duration=60):
    policy = CloudflarePolicy(
        api,
        account_id=ACCOUNT,
        application_id=APP,
        policy_id=POLICY,
        login_method_id=OTP,
    )
    return Registrar(policy, ROOM_CODE, duration, capacity, clock=clock)


def serve_test_registrar(socket_path):
    api = FakeCloudflare()
    try:
        serve(socket_path, make_registrar(api))
    finally:
        print("TEST_WRITES " + json.dumps(api.writes), flush=True)


class SignupTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeCloudflare()
        self.now = 100.0

    def new_registrar(self, capacity=2):
        return make_registrar(self.api, capacity, clock=lambda: self.now)

    def test_unique_email_edits_only_the_dedicated_policy(self):
        registrar = self.new_registrar()
        self.assertEqual(registrar.register(request_data()), "authorized")
        self.assertEqual(registrar.register(request_data()), "authorized")
        self.assertEqual(len(self.api.writes), 1)
        path, payload = self.api.writes[0]
        self.assertEqual(path, POLICY_PATH)
        self.assertCountEqual(payload["include"], [email_rule(SEED), email_rule(FIRST)])
        self.assertEqual(payload["decision"], "allow")
        self.assertEqual(payload["require"], [{"login_method": {"id": OTP}}])
        self.assertEqual(payload["session_duration"], "15m")
        self.assertTrue(all(key not in payload for key in ("id", "uid", "account_id", "app_count")))
        self.assertEqual(self.api.calls[-1][:2], ("GET", POLICY_PATH))

    def test_two_concurrent_signups_keep_both_emails(self):
        registrar = self.new_registrar()
        entered, release = threading.Event(), threading.Event()
        second_started = threading.Event()
        self.api.put_gate = (entered, release)

        def register_second_email():
            second_started.set()
            return registrar.register(request_data(SECOND))

        with ThreadPoolExecutor(max_workers=2) as workers:
            first = workers.submit(registrar.register, request_data(FIRST))
            try:
                self.assertTrue(entered.wait(3), "The first signup did not reach the API")
                second = workers.submit(register_second_email)
                self.assertTrue(second_started.wait(3), "The second signup did not start")
            finally:
                release.set()
            self.assertEqual(first.result(timeout=3), "authorized")
            self.assertEqual(second.result(timeout=3), "authorized")

        self.assertEqual([path for path, _ in self.api.writes], [POLICY_PATH, POLICY_PATH])
        self.assertCountEqual(self.api.policy["include"], [email_rule(SEED), email_rule(FIRST), email_rule(SECOND)])

    def test_ambiguous_applied_write_is_confirmed_without_repeating_it(self):
        registrar = self.new_registrar()
        self.api.lose_next_write_reply = True
        self.assertEqual(registrar.register(request_data()), "authorized")
        self.assertEqual(registrar.register(request_data()), "authorized")
        self.assertEqual(len(self.api.writes), 1)
        self.assertIn(email_rule(FIRST), self.api.policy["include"])
        self.assertIn(("GET", POLICY_PATH), [call[:2] for call in self.api.calls[-3:]])

    def test_unconfirmed_write_blocks_further_writes_until_reconciled(self):
        registrar = self.new_registrar()
        self.api.defer_next_write = True
        self.assertEqual(registrar.register(request_data(FIRST)), "pending")
        self.assertEqual(registrar.register(request_data(FIRST)), "pending")
        self.assertEqual(registrar.register(request_data(SECOND)), "pending")
        self.assertEqual(len(self.api.writes), 1)

        self.api.policy.update(self.api.deferred_write)
        self.assertEqual(registrar.register(request_data(FIRST)), "authorized")
        self.assertEqual(registrar.register(request_data(SECOND)), "authorized")
        self.assertEqual(len(self.api.writes), 2)
        self.assertCountEqual(self.api.policy["include"], [email_rule(SEED), email_rule(FIRST), email_rule(SECOND)])

    def test_origin_with_too_many_wrong_codes_must_wait_before_retrying(self):
        registrar = make_registrar(self.api, clock=lambda: self.now, duration=120)
        for _ in range(256):
            result = registrar.register(request_data(code="wrong-room-code-42"))
            if result == "limited":
                break
            self.assertEqual(result, "invalid")
        else:
            self.fail("Repeated incorrect room codes were never rate limited")

        self.assertEqual(registrar.register(request_data()), "limited")
        self.assertEqual(self.api.writes, [])
        self.now += 61
        self.assertEqual(registrar.register(request_data()), "authorized")

    def test_invalid_inputs_leave_the_policy_untouched(self):
        registrar = self.new_registrar()
        for request in (request_data(code="wrong"), request_data(email="missing-at-sign"), request_data(email=7)):
            with self.subTest(request=request):
                self.assertEqual(registrar.register(request), "invalid")
        self.assertEqual(self.api.writes, [])

    def test_window_close_prevents_new_writes(self):
        registrar = self.new_registrar()
        self.assertEqual(registrar.register(request_data()), "authorized")
        self.now += 61
        self.assertEqual(registrar.register(request_data(SECOND)), "closed")
        self.assertEqual(len(self.api.writes), 1)

    def test_full_window_preserves_existing_registration(self):
        registrar = self.new_registrar(capacity=1)
        self.assertEqual(registrar.register(request_data(FIRST)), "authorized")
        self.assertEqual(registrar.register(request_data(SECOND)), "full")
        self.assertEqual(registrar.register(request_data(FIRST)), "authorized")
        self.assertCountEqual(self.api.policy["include"], [email_rule(SEED), email_rule(FIRST)])
        self.assertEqual(len(self.api.writes), 1)

    def test_policy_drift_and_new_attachment_prevent_writes(self):
        for change in ("requirements", "attachment", "application"):
            with self.subTest(change=change):
                self.api = FakeCloudflare()
                registrar = self.new_registrar()
                if change == "requirements":
                    self.api.policy["require"] = [{"login_method": {"id": OTHER}}]
                elif change == "attachment":
                    self.api.policy["app_count"] = 2
                else:
                    self.api.application["policies"] = [{"id": OTHER}]
                self.assertEqual(registrar.register(request_data()), "closed")
                self.assertEqual(self.api.writes, [])


@unittest.skipUnless(hasattr(socket, "AF_UNIX"), "The enrollment processes use a Unix socket")
class EnrollmentHTTPTests(unittest.TestCase):
    @staticmethod
    def request(port, method, path, fields=None, *, origin=None):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=6)
        try:
            body = None if fields is None else urlencode(fields).encode()
            headers = {} if body is None else {
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": f"http://127.0.0.1:{port}" if origin is None else origin,
            }
            connection.request(method, path, body=body, headers=headers)
            reply = connection.getresponse()
            return reply.status, reply.read().decode("utf-8")
        finally:
            connection.close()

    def test_http_form_flows_through_unix_socket_to_exact_rule(self):
        from inscricao_a2a import EnrollmentServer

        with tempfile.TemporaryDirectory() as directory:
            socket_path = Path(directory, "cadastro.sock")
            command = "from test_autoinscricao_a2a import serve_test_registrar; " \
                      "import sys; serve_test_registrar(sys.argv[1])"
            process = subprocess.Popen(
                [sys.executable, "-c", command, str(socket_path)],
                cwd=Path(__file__).resolve().parent,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                deadline = time.monotonic() + 5
                while not socket_path.is_socket() and process.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.01)
                self.assertTrue(socket_path.is_socket(), "Fixture registrar did not open its Unix socket")

                with EnrollmentServer(socket_path, port=0) as server:
                    thread = threading.Thread(target=server.serve_forever)
                    thread.start()
                    try:
                        port = server.server_port
                        status, body = self.request(port, "GET", "/entrar")
                        self.assertEqual(status, 200)
                        self.assertNotIn(ROOM_CODE, body)
                        self.assertEqual(self.request(port, "GET", "/")[0], 404)
                        fields = {"email": FIRST, "code": ROOM_CODE}
                        self.assertEqual(self.request(port, "POST", "/entrar", fields, origin="https://other.example.test")[0], 403)
                        self.assertEqual(self.request(port, "POST", "/entrar", {**fields, "country": "BR"})[0], 400)
                        self.assertEqual(self.request(port, "POST", "/entrar", {**fields, "code": "wrong"})[0], 400)
                        status, body = self.request(port, "POST", "/entrar", fields)
                        self.assertEqual(status, 200)
                        self.assertNotIn(FIRST, body)
                        self.assertNotIn(ROOM_CODE, body)
                        self.assertEqual(self.request(port, "POST", "/entrar", fields)[0], 200)
                    finally:
                        server.shutdown()
                        thread.join(timeout=4)
                        self.assertFalse(thread.is_alive())
            finally:
                if process.poll() is None:
                    process.terminate()
                try:
                    stdout, stderr = process.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
                    raise

            self.assertEqual(process.returncode, 0, stderr)
            self.assertFalse(socket_path.exists())
            write_rows = [line.removeprefix("TEST_WRITES ") for line in stdout.splitlines() if line.startswith("TEST_WRITES ")]
            self.assertEqual(len(write_rows), 1, stdout)
            writes = json.loads(write_rows[0])
            self.assertEqual(len(writes), 1)
            self.assertEqual(writes[0][0], POLICY_PATH)
            self.assertCountEqual(writes[0][1]["include"], [email_rule(SEED), email_rule(FIRST)])


if __name__ == "__main__":
    unittest.main()
