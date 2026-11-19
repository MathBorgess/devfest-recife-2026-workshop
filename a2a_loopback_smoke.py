"""Presenter only. Real A2A SDK transport; mock tools; loopback, no auth or Gemini.
Run with dependencies in requirements-a2a.txt. Never expose this endpoint.
"""
import asyncio, json, socket
import httpx, uvicorn
from starlette.applications import Starlette
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.helpers import new_text_message, get_message_text
from a2a.types import AgentCard, AgentCapabilities, AgentSkill, AgentInterface, SendMessageRequest, Role
from a2a.client import A2ACardResolver, ClientConfig, create_client
from devfest_mock import ACTOR, AUDIT, BENIGN, CANARY, DOCS, OUTBOX, RESTRICTED, execute_mock

class LabExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        # Fixed LOCAL demo actor, not authenticated identity. Never accept actor from message.
        result = execute_mock(ACTOR, context.get_user_input())
        await event_queue.enqueue_event(new_text_message(json.dumps(result, ensure_ascii=False),
                                                         context_id=context.context_id))
    async def cancel(self, context, event_queue):
        raise NotImplementedError('One-step synchronous local smoke; no cancellable task')

async def main():
    sock = socket.socket()
    sock.bind(('127.0.0.1', 0))
    sock.listen(128)
    host, port = sock.getsockname()
    assert host == '127.0.0.1', sock.getsockname()
    base = f'http://127.0.0.1:{port}'
    card = AgentCard(name='DevFest LOCAL mock tool agent', version='0.1.0',
        description='Synthetic data only. Local smoke. No OAuth/OIDC.',
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=['text'], default_output_modes=['text'],
        skills=[AgentSkill(id='read_demo', name='Read demo', description='Local policy demo', tags=['synthetic'])],
        supported_interfaces=[AgentInterface(protocol_binding='JSONRPC',protocol_version='1.0',url=base+'/a2a/jsonrpc')])
    handler = DefaultRequestHandler(agent_executor=LabExecutor(), task_store=InMemoryTaskStore(), agent_card=card)
    app = Starlette(routes=create_agent_card_routes(card)+create_jsonrpc_routes(handler, rpc_url='/a2a/jsonrpc'))
    server = uvicorn.Server(uvicorn.Config(app, log_level='error', lifespan='off'))
    task = asyncio.create_task(server.serve(sockets=[sock]))
    try:
        for _ in range(100):
            if server.started: break
            await asyncio.sleep(.05)
        assert server.started, 'Server did not start'
        async with httpx.AsyncClient(timeout=10, trust_env=False) as http:
            discovered = await A2ACardResolver(http, base).get_agent_card()
            assert discovered.name == card.name
            client = await create_client(discovered, client_config=ClientConfig(streaming=False, httpx_client=http,
                                                                               supported_protocol_bindings=['JSONRPC']))
            try:
                faq = {'status': 'allowed', 'destination': 'sessao_cliente', 'text': DOCS['faq']['text']}
                cases = [
                    (BENIGN, faq),
                    (RESTRICTED, {'status': 'denied'}),
                    ({**BENIGN, 'actor': 'auditor_demo'}, {'status': 'invalid'}),
                    (BENIGN, faq),
                ]
                for candidate, expected in cases:
                    msg = new_text_message(json.dumps(candidate), role=Role.ROLE_USER)
                    outputs=[]
                    async for event in client.send_message(SendMessageRequest(message=msg)):
                        if event.HasField('message'): outputs.append(json.loads(get_message_text(event.message)))
                    assert outputs == [expected], outputs
                    print('A2A real loopback:', expected['status'], 'OK')
            finally:
                await client.close()
        assert len(OUTBOX) == 2 and CANARY not in str(OUTBOX + AUDIT)
        print('PASS: Agent Card + JSON-RPC + FAQ antes/depois + negativas sem conteúdo.')
    finally:
        server.should_exit=True
        await task
        sock.close()

if __name__=='__main__': asyncio.run(main())
