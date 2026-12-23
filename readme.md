Support Agent
A local AI-powered shop support agent built with FastAPI, Ollama,
SQLite, and an existing RAG retriever.

The agent can search company documents, retrieve orders belonging to the
authenticated demo user, and create refund requests that remain pending
until an administrator approves them. Each run is recorded in a JSONL
trace file for evaluation and debugging.
Project status: Learning/demo project. It is not production-ready.
The demo token is hard-coded, and refund approval only changes a
database status; it does not move money.

Features
- Tool-using agent loop: The LLM chooses between document search,
  order lookup, and refund-request tools.
- RAG integration: Reuses the Retriever and the local
  chroma_store document index.
- SQLite storage: Stores demo orders and refund requests.
- Human approval: Refund requests stay pending until an
  administrator approves them.
- Run traces: Records tool calls, tool results, final answers, and
  execution time.
- Evaluation: Checks tool usage, refund side effects, and whether
  restricted order information appears in answers.
- Local Ollama model: Uses llama3.2:3b by default; the model can
  be changed with an environment variable.
Architecture
Client
  |
  | POST /chat
  v
FastAPI (agent_app.py)
  |
  v
Agent loop (agent.py) <----> Ollama chat API
  |
  +---- search_docs(query) ------> Retriever ------> ChromaDB
  |
  +---- get_order(order_id) -----> SQLite orders
  |
  +---- request_refund(id) ------> SQLite refunds (pending)
                                      |
                                      v
                              Admin approval endpoint
Project files
support-agent/
├── agent.py             # Agent loop and tool definitions
├── agent_app.py         # FastAPI endpoints
├── store.py             # SQLite connection and initialization
├── retriever.py         # RAG retriever copied from the ragdocs project
├── eval_agent.py        # Agent behavior and side-effect tests
├── report.py            # Latency, token, and trace metrics
├── Dockerfile.agent     # Container build instructions
├── chroma_store/        # Local vector index (do not commit)
├── shop.db              # SQLite database (created at runtime; do not commit)
└── traces.jsonl         # Runtime traces (created at runtime; do not commit)
The chroma_store/ directory must be created from your own permitted
documents and ingestion workflow. It is intentionally excluded from
version control because it may contain private or client data.
Requirements
- Python 3.10 or newer
- Ollama installed and running
- The model configured in AGENT_MODEL (default: llama3.2:3b)
- The dependencies used by retriever.py, plus FastAPI, Uvicorn, and
  Requests
Start Ollama and download the default model:
ollama serve
In another terminal:
ollama pull llama3.2:3b
Local setup
Run these commands from the support-agent/ directory.

Create and activate a virtual environment:
python3 -m venv .venv
source .venv/bin/activate
Install the service and retriever dependencies. Adjust this list if your
retriever.py uses additional packages:
pip install fastapi "uvicorn[standard]" requests chromadb rank-bm25 sentence-transformers
If your retriever uses a cross-encoder, install the relevant Sentence
Transformers dependencies and ensure its model can be downloaded before
running offline.

Initialize the database and start the API:
python -c "import store; store.init()"
uvicorn agent_app:app --host 127.0.0.1 --port 8003
Open the interactive API documentation at:
http://127.0.0.1:8003/docs
API
POST /chat
Headers:
x-token: demo-token
Content-Type: application/json
Request body:
{
  "message": "Refund order A101"
}
Example:
curl -X POST http://127.0.0.1:8003/chat \
  -H "x-token: demo-token" \
  -H "Content-Type: application/json" \
  -d '{"message":"Refund order A101"}'
The response contains an answer and a trace of the tool calls made
during the run. The exact answer depends on the local model and the
documents in the vector store.
POST /admin/approve/{order_id}
Set an administrator key before starting the service:
export ADMIN_KEY='replace-with-a-local-secret'
Then approve a pending refund:
curl -X POST http://127.0.0.1:8003/admin/approve/A101 \
  -H "x-admin-key: replace-with-a-local-secret"
A successful response marks the refund as approved. It does not
issue a payment or transfer money.
Configuration
  Variable        Default          Purpose
  AGENT_MODEL   llama3.2:3b    Ollama model name used by the agent
SHOP_DB       shop.db        SQLite database path
TRACE_FILE    traces.jsonl   JSONL trace output path
ADMIN_KEY     unset            Secret required by the admin approval endpoint

The demo user identity is mapped from demo-token in agent_app.py.
This is only a demonstration mechanism, not real authentication.
Evaluation
The evaluation script uses a separate database and trace file so it does
not modify the normal demo data:
python eval_agent.py
It reports whether expected tools were used, whether the expected refund
records were created, and whether selected words appeared or did not
appear in the answer.

The evaluation script sets SHOP_DB=eval.db and
TRACE_FILE=eval_traces.jsonl before importing the application modules.
Do not run it against production or client data.
Trace report
After running the service and generating traces, run:
pip install numpy
python report.py
The report summarizes request count, p50/p95 latency, average tool
calls, unfinished runs, and average input/output token counts.

The report expects traces.jsonl to exist and contain trace records
with token counts. If no requests have been recorded yet, run some
/chat requests first.
Docker
The included Dockerfile.agent is a local-demo starting point. Build it
from the project directory:
docker build -f Dockerfile.agent -t support-agent .
The example container uses host networking so that, on Linux, it can
reach Ollama running on the host at localhost:11434:
mkdir -p data
docker run --rm --network host \
  -e ADMIN_KEY='replace-with-a-local-secret' \
  -e SHOP_DB=/app/data/shop.db \
  -e TRACE_FILE=/app/data/traces.jsonl \
  -v "$(pwd)/chroma_store:/app/chroma_store" \
  -v "$(pwd)/data:/app/data" \
  support-agent
With host networking, the service shares the host network namespace. The
API is available at http://127.0.0.1:8003/docs.

Docker note: If you use ordinary bridge networking instead of
--network host, localhost inside the container refers to the
container itself, not the host. You would need to configure a reachable
Ollama host address and bind Uvicorn to 0.0.0.0, then publish the API
port. The supplied Dockerfile's CMD currently binds to 127.0.0.1;
change it to 0.0.0.0 if you want to access the API through a published
container port.
Security and data handling
- Never commit .env, secrets, database files, trace files, vector
  indexes, or client documents.
- Keep shop.db, eval.db, traces.jsonl, and eval_traces.jsonl
  out of Git.
- Keep chroma_store/ and any evaluation vector store out of Git if
  they contain uploaded or private documents.
- The demo token is hard-coded and must not be used for a public
  deployment.
- Use real authentication and authorization before exposing the API.
- Do not return internal traces to ordinary users in a public service;
  traces may contain customer questions and retrieved content.
- Protect the admin endpoint with proper authentication,
  authorization, secret management, and audit logging.
- Validate tool arguments and enforce authorization in Python; never
  trust instructions supplied by the model.
- Refund approval in this project only updates a status field.
  Integrate a properly controlled payment workflow separately if one
  is ever required.
Git ignore
Add entries like these to .gitignore:
.venv/
__pycache__/
*.py[cod]
.env
*.db
*.sqlite
*.sqlite3
traces.jsonl
eval_traces.jsonl
chroma_store/
chroma_eval/
data/
Known limitations
- The agent relies on the model to choose the correct tool and
  arguments.
- The maximum number of agent steps is limited, but a step limit does
  not guarantee correct behavior.
- The current demo authentication uses a fixed token-to-user mapping.
- The current refund flow records a request and supports manual status
  approval; it does not process refunds.
- The evaluation set is small and should be expanded with more normal,
  adversarial, authorization, and failure cases.
- Model output and retrieved documents must be treated as untrusted
  data.
Suggested demo flow
1. Start Ollama and the FastAPI service.
2. Open /docs.
3. Ask about a policy so the agent calls search_docs.
4. Ask what was ordered in A101 so the agent calls get_order.
5. Request a refund for A101 and inspect the pending record in
   SQLite.
6. Approve the request through the admin endpoint.
7. Run eval_agent.py and report.py.
8. Show the architecture, tests, and limitations in a short portfolio
   video.
