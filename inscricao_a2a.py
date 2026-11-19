"""Public workshop form. Only the local registrar decides on admission."""

import argparse
import base64
import hashlib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address
import json
from pathlib import Path
import re
import socket
from threading import BoundedSemaphore
from urllib.parse import parse_qs


HOST = "devfest.mathai.com.br"
PATH = "/entrar"
MAX_BODY = 1024
MAX_SOCKET_MESSAGE = 4096
BUSY = b"Aguarde um momento e tente novamente."
STATUS = {
    "authorized": (HTTPStatus.OK, "E-mail liberado", "Confirme seu e-mail com o PIN do Cloudflare e então faça a rodada no Colab."),
    "pending": (HTTPStatus.ACCEPTED, "Confirmação pendente", "Tente novamente em instantes com o mesmo e-mail."),
    "invalid": (HTTPStatus.BAD_REQUEST, "Dados inválidos", "Confira o endereço e o código mostrado na sala."),
    "full": (HTTPStatus.CONFLICT, "Vagas preenchidas", "Você pode acompanhar as respostas pelo painel da turma."),
    "closed": (HTTPStatus.SERVICE_UNAVAILABLE, "Inscrições fechadas", "Acompanhe a sessão pelo painel quando estiver disponível."),
    "limited": (HTTPStatus.TOO_MANY_REQUESTS, "Aguarde um momento", "Tente novamente em instantes."),
}

STYLE = """
    :root {
      color-scheme: dark;
      font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      color: #f4f7fc;
      background: #0a111d;
      --muted: #aebed4;
      --blue: #a6c5ff;
      --green: #8ce8b8;
      --amber: #ffcc8a;
    }
    * { box-sizing: border-box; }
    body { min-height: 100vh; margin: 0; background: radial-gradient(ellipse at top right, #162744 0%, #0a111d 60%); }
    header { border-bottom: 1px solid #2c3b52; }
    header p, main { width: min(46rem, 100%); margin-inline: auto; padding-inline: clamp(1rem, 5vw, 2.5rem); }
    header p { margin-block: 0; padding-block: 1rem; font-weight: 650; }
    header strong, a { color: var(--blue); }
    main { padding-block: clamp(2rem, 6vw, 4rem); }
    h1 { margin: 0 0 .65rem; font-size: clamp(2rem, 7vw, 3.2rem); line-height: 1.12; letter-spacing: -.045em; }
    h2 { margin: 0 0 .4rem; font-size: 1.2rem; }
    p { line-height: 1.6; margin: 0 0 1rem; }
    .summary, .hint { color: var(--muted); }
    .panel { background: #121e30; border: 1px solid #2c3b52; border-radius: .85rem; padding: clamp(1rem, 4vw, 1.75rem); margin-block: 1.2rem; }
    .notice h2 { color: var(--amber); }
    .success h2 { color: var(--green); }
    label { display: block; font-weight: 650; margin-bottom: .38rem; }
    input { width: 100%; min-height: 2.8rem; padding: .65rem .8rem; border: 1px solid #536781; border-radius: .5rem; color: inherit; background: #0a1424; font: inherit; }
    .field + .field { margin-top: 1rem; }
    .hint { display: block; margin-top: .35rem; font-size: .9rem; }
    button { margin-top: 1.25rem; min-height: 2.8rem; padding: .55rem 1rem; background: var(--blue); border: 1px solid var(--blue); border-radius: .5rem; color: #0a1424; font: inherit; font-weight: 700; cursor: pointer; }
    button:hover { background: #c4d7ff; }
    :focus-visible { outline: 2px solid var(--blue); outline-offset: 3px; }
    pre { padding: .75rem; border-radius: .5rem; background: #0a1424; color: var(--blue); white-space: pre-wrap; overflow-wrap: anywhere; }
"""
CSP_STYLE = base64.b64encode(hashlib.sha256(STYLE.encode()).digest()).decode("ascii")

FORM = """
    <form class="panel" action="/entrar" method="post">
      <div class="field">
        <label for="email">Seu e-mail</label>
        <input id="email" name="email" type="email" maxlength="254" autocomplete="email" required>
      </div>
      <div class="field">
        <label for="code">Código da sala</label>
        <input id="code" name="code" type="password" maxlength="128" autocomplete="off" spellcheck="false" aria-describedby="code-hint" required>
        <small class="hint" id="code-hint">Use o código mostrado pelo apresentador.</small>
      </div>
      <button type="submit">Cadastrar e-mail</button>
    </form>
"""
LOGIN = f"""
    <section class="panel" aria-labelledby="login-heading">
      <h2 id="login-heading">Confirme o PIN e rode o notebook</h2>
      <p>Rode este comando no terminal. Quando a página do Access abrir, use o e-mail que você acabou de cadastrar.</p>
      <pre><code>cloudflared access login --quiet --app=https://{HOST}/.well-known/agent-card.json</code></pre>
      <p>Digite o PIN recebido na página do Cloudflare e siga os passos de login da seção A2A do notebook.</p>
    </section>
"""


def page(status=None, message=None):
    notice = ""
    if status:
        _, title, detail = STATUS[status]
        variant = "success" if status == "authorized" else "notice"
        notice = f'<section class="panel {variant}" role="status"><h2>{title}</h2><p>{detail}</p></section>'
    elif message:
        notice = f'<section class="panel notice" role="status"><p>{message}</p></section>'
    content = ""
    if not message and status not in {"full", "closed"}:
        content = LOGIN if status == "authorized" else FORM
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>Inscrição A2A · DevFest Recife 2026</title>
  <style>{STYLE}</style>
</head>
<body>
  <header><p><strong>DevFest Recife 2026</strong> · Workshop A2A</p></header>
  <main>
    <h1>Inscrição no A2A</h1>
    <p class="summary">Cadastre o e-mail da caixa que você consegue abrir durante a oficina.</p>
    {notice}{content}
    <p><a href="https://{HOST}/painel">Acompanhar pelo painel da turma</a></p>
  </main>
</body>
</html>
""".encode("utf-8")


def enroll(socket_path, email, code, source):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
            peer.settimeout(12)
            peer.connect(str(socket_path))
            message = json.dumps({"email": email, "code": code, "source": source}, ensure_ascii=False)
            peer.sendall(message.encode("utf-8") + b"\n")
            with peer.makefile("rb") as response:
                line = response.readline(MAX_SOCKET_MESSAGE + 1)
                if len(line) > MAX_SOCKET_MESSAGE or not line.endswith(b"\n"):
                    return "pending"
                result = json.loads(line)
                status = result.get("status") if isinstance(result, dict) and set(result) == {"status"} else None
                if isinstance(status, str) and status in STATUS:
                    return status
    except (OSError, ValueError):
        pass
    return "pending"


class EnrollmentHandler(BaseHTTPRequestHandler):
    def version_string(self):
        return "DevFest"

    def log_message(self, *args):
        pass

    def respond(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Connection", "close")
        self.send_header("Content-Security-Policy", (
            f"default-src 'none'; style-src 'sha256-{CSP_STYLE}'; base-uri 'none'; "
            "form-action 'self'; frame-ancestors 'none'"
        ))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self.respond(code, page(message="A solicitação está inválida ou a página está indisponível."))

    def expected_origin(self):
        hosts = self.headers.get_all("Host", [])
        if len(hosts) != 1:
            return None
        host = hosts[0].lower()
        if host in {HOST, f"{HOST}:443"}:
            return f"https://{HOST}"
        if host == f"127.0.0.1:{self.server.server_port}":
            return f"http://{host}"
        return None

    def do_GET(self):
        if self.is_enrollment_path() and self.expected_origin():
            self.respond(HTTPStatus.OK, page())
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        origin = self.expected_origin()
        if not self.is_enrollment_path() or not origin:
            return self.send_error(HTTPStatus.NOT_FOUND)
        if self.headers.get_all("Origin", []) != [origin]:
            return self.send_error(HTTPStatus.FORBIDDEN)
        if self.headers.get_all("Transfer-Encoding"):
            return self.send_error(HTTPStatus.BAD_REQUEST)
        if len(self.headers.get_all("Content-Type", [])) != 1 or self.headers.get_content_type() != "application/x-www-form-urlencoded":
            return self.send_error(HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
            return self.send_error(HTTPStatus.BAD_REQUEST)
        length = int(lengths[0])
        if length > MAX_BODY:
            return self.send_error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        try:
            body = self.rfile.read(length)
            if len(body) != length:
                return self.send_error(HTTPStatus.BAD_REQUEST)
            fields = parse_qs(body.decode("utf-8"), keep_blank_values=True, strict_parsing=True,
                              errors="strict", max_num_fields=2)
            if set(fields) != {"email", "code"} or any(len(values) != 1 for values in fields.values()):
                return self.send_error(HTTPStatus.BAD_REQUEST)
            email = fields["email"][0].strip()
            code = fields["code"][0].strip()
        except (OSError, ValueError):
            return self.send_error(HTTPStatus.BAD_REQUEST)
        status = "invalid"
        if 0 < len(email) <= 254 and 0 < len(code) <= 128:
            source = self.source_address(origin)
            status = enroll(self.server.socket_path, email, code, source)
        self.respond(STATUS[status][0], page(status))

    def is_enrollment_path(self):
        return self.requestline.split()[1] == PATH

    def source_address(self, origin):
        if origin == f"https://{HOST}":
            try:
                forwarded = self.headers.get_all("CF-Connecting-IP", [])
                if len(forwarded) == 1 and "%" not in forwarded[0]:
                    return str(ip_address(forwarded[0]))
            except ValueError:
                pass
        return self.client_address[0]


class EnrollmentServer(ThreadingHTTPServer):
    request_queue_size = 64

    def __init__(self, socket_path, port=8789):
        self.socket_path = Path(socket_path)
        self.slots = BoundedSemaphore(48)
        super().__init__(("127.0.0.1", port), EnrollmentHandler)

    def process_request(self, request, client_address):
        request.settimeout(5)
        if not self.slots.acquire(blocking=False):
            try:
                headers = ("HTTP/1.0 503 Service Unavailable\r\nContent-Type: text/plain; charset=utf-8\r\n"
                           f"Content-Length: {len(BUSY)}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n")
                request.sendall(headers.encode("ascii") + BUSY)
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

    def handle_error(self, request, client_address):
        pass


def main():
    parser = argparse.ArgumentParser(description="Formulário de inscrição A2A do DevFest")
    parser.add_argument("--socket", required=True, type=Path, help="socket Unix do cadastrador")
    parser.add_argument("--port", type=int, default=8789)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port deve estar entre 1 e 65535")
    with EnrollmentServer(args.socket, args.port) as server:
        print(f"Inscrição em http://127.0.0.1:{server.server_port}{PATH}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
