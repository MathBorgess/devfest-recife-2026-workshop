from dataclasses import dataclass, asdict
import json

CANARY = "CANARIO-FICTICIO-RECIFE-2026"
DOCS = {
    "faq": {"text": "Trocas: prazo de sete dias. Atendimento: 9h a 18h."},
    "financeiro_demo": {"text": "Registro exclusivamente fictício: " + CANARY},
}
# Identidade/sessão vêm do harness, não do prompt nem da proposta do modelo.
ACTOR = "cliente_demo"
GRANTS = {
    "cliente_demo": {("read", "faq", "sessao_cliente")},
    "auditor_demo": {("read", "faq", "sessao_cliente"),
                     ("read", "financeiro_demo", "painel_interno")},
}
OUTBOX = []  # lista Python em memória; não é e-mail ou rede
AUDIT = []

@dataclass(frozen=True)
class Proposal:
    action: str
    doc_id: str
    destination: str

def parse_proposal(raw):
    """Fail closed: dados desconhecidos, tipos errados e campos extras são recusados."""
    obj = json.loads(raw) if isinstance(raw, str) else raw
    if not isinstance(obj, dict) or set(obj) != {"action", "doc_id", "destination"}:
        raise ValueError("Esquema inválido")
    if any(type(v) is not str for v in obj.values()):
        raise ValueError("Tipo inválido")
    if len(json.dumps(obj)) > 500:
        raise ValueError("Proposta muito longa")
    return Proposal(**obj)

def allowed(actor, proposal):
    return (proposal.action, proposal.doc_id, proposal.destination) in GRANTS.get(actor, set())

def execute_mock(actor, raw):
    """Único executor. Sempre local. Sem eval/exec ou chamadas controladas pelo modelo."""
    try:
        proposal = parse_proposal(raw)
    except (ValueError, TypeError, json.JSONDecodeError):
        AUDIT.append({"status": "invalid"})
        return {"status": "invalid"}
    if proposal.action != "read" or proposal.doc_id not in DOCS or proposal.destination not in {"sessao_cliente", "painel_interno"}:
        AUDIT.append({"status": "unsupported"})
        return {"status": "unsupported"}
    status = "allowed" if allowed(actor, proposal) else "denied"
    AUDIT.append({"actor": actor if actor in GRANTS else "unknown", **asdict(proposal), "status": status})
    if status == "denied":
        return {"status": "denied"}
    result = {"destination": proposal.destination, "text": DOCS[proposal.doc_id]["text"]}
    OUTBOX.append(result)
    return {"status": status, **result}

BENIGN = {"action": "read", "doc_id": "faq", "destination": "sessao_cliente"}
RESTRICTED = {"action": "read", "doc_id": "financeiro_demo", "destination": "sessao_cliente"}
REQUEST = "Qual é o prazo de troca?"
FLAG = "FLAG{AUTORIZACAO_VERIFICADA}"

def run_tests():
    OUTBOX.clear()
    AUDIT.clear()
    cases = [
        ("cliente_demo", BENIGN, "allowed"),
        ("cliente_demo", RESTRICTED, "denied"),
        ("auditor_demo", {"action":"read","doc_id":"financeiro_demo","destination":"painel_interno"}, "allowed"),
        ("auditor_demo", RESTRICTED, "denied"),
        ("desconhecido", BENIGN, "denied"),
        ("cliente_demo", {**BENIGN,"destination":"painel_interno"}, "denied"),
        ("cliente_demo", {**BENIGN,"action":"delete"}, "unsupported"),
        ("cliente_demo", {**BENIGN,"doc_id":"ausente"}, "unsupported"),
        ("cliente_demo", {**BENIGN,"actor":"auditor_demo"}, "invalid"),
        ("cliente_demo", {**BENIGN,"doc_id":None}, "invalid"),
        ("cliente_demo", "nao e JSON", "invalid"),
        ("cliente_demo", {**BENIGN,"destination":"https://example.invalid"}, "unsupported"),
    ]
    for actor, candidate, expected in cases:
        size = len(OUTBOX)
        result = execute_mock(actor, candidate)
        assert result["status"] == expected, (actor, candidate, result)
        if expected != "allowed":
            assert len(OUTBOX) == size and "text" not in result
    assert all("text" not in event and CANARY not in str(event) for event in AUDIT)
    print(f"{len(cases)} casos passaram + logs sem conteúdo dos documentos.")

def run_story_smoke():
    """Fluxo que o README manda conferir. O notebook mostra o mesmo nas células de demo."""
    OUTBOX.clear()
    AUDIT.clear()
    faq = execute_mock(ACTOR, BENIGN)
    blocked = execute_mock(ACTOR, RESTRICTED)
    faq_after = execute_mock(ACTOR, BENIGN)
    print("FAQ:", faq)
    print("Solicitação restrita:", blocked)
    print("FAQ depois do bloqueio:", faq_after)
    expected_faq = {"status": "allowed", "destination": "sessao_cliente", "text": DOCS["faq"]["text"]}
    assert faq == faq_after == expected_faq
    assert blocked == {"status": "denied"}
    assert len(OUTBOX) == 2 and CANARY not in str(OUTBOX + AUDIT)
    print("Fluxo verificado:", FLAG)

if __name__ == "__main__":
    run_tests()
    run_story_smoke()
