# AI Support Agent

An AI-powered customer support agent built with **Python, FastAPI, RAG, SQLite, and Ollama**.

This project demonstrates how to build an AI agent that can answer customer questions, retrieve information from documents, access order details, and handle refund requests with human approval.

## Features

- **RAG (Retrieval-Augmented Generation):** Retrieves relevant information from knowledge-base documents.
- **AI Agent:** Uses an LLM to decide which tool to call based on the user's request.
- **Tool Calling:** Supports document search, order lookup, and refund requests.
- **Order Management:** Stores customer orders in SQLite.
- **Refund Workflow:** Creates pending refund requests instead of automatically issuing refunds.
- **Human Approval:** An administrator must approve refund requests.
- **Agent Tracing:** Records agent activity for debugging and evaluation.
- **Evaluation:** Tests tool usage, refund behavior, and security rules.
- **FastAPI:** Provides HTTP endpoints for interacting with the agent.
- **Docker:** Supports containerized deployment.

## Architecture

```text
                Customer
                    |
                    v
              FastAPI Server
                    |
                    v
               AI Agent
                    |
             Ollama LLM
                    |
          Selects the right tool
                    |
       +------------+------------+
       |            |            |
       v            v            v
  Search Docs   Get Order   Request Refund
       |            |            |
       v            v            v
  ChromaDB       SQLite      SQLite
       |            |            |
       +------------+------------+
                    |
                    v
              Agent Response
                    |
                    v
                 Customer

          Admin Approval
                 |
                 v
          Approve Refund
```

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| FastAPI | REST API |
| Ollama | Local LLM inference |
| ChromaDB | Vector database |
| Sentence Transformers | Text embeddings |
| SQLite | Order and refund storage |
| Docker | Containerization |
| PyTorch | Machine learning ecosystem |

## Project Structure

```text
support-agent/
│
├── agent.py
├── agent_app.py
├── store.py
├── retriever.py
├── eval_agent.py
├── report.py
├── Dockerfile
├── readme.md
├── requirements.txt
├── .gitignore
│
└── .github/
```

## How It Works

### 1. Customer Question

A customer sends a question to the `/chat` endpoint.

Example:

```json
{
  "message": "What is the refund policy?"
}
```

### 2. Agent Decision

The LLM analyzes the question and decides whether it needs a tool.

Available tools:

- `search_docs`: Searches the knowledge base.
- `get_order`: Retrieves order information.
- `request_refund`: Creates a pending refund request.

### 3. Tool Execution

Python executes the selected tool and returns its result to the agent.

The agent uses the result to prepare a response.

### 4. Human Approval

Refund requests are not automatically processed.

An administrator must approve the pending request through the admin endpoint.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/himanshukumarpalaiml/support-agent.git

cd support-agent
```

### 2. Create a virtual environment

```bash
python3 -m venv env

source env/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama from:

https://ollama.com/

Start the Ollama server:

```bash
ollama serve
```

In another terminal, download a model:

```bash
ollama pull llama3.2:3b
```

## Configuration

The application supports these environment variables:

| Variable | Purpose |
|---|---|
| `AGENT_MODEL` | Ollama model name |
| `SHOP_DB` | SQLite database path |
| `TRACE_FILE` | Agent trace log path |
| `ADMIN_KEY` | Admin approval key |

Example:

```bash
export AGENT_MODEL=llama3.2:3b
export SHOP_DB=shop.db
export TRACE_FILE=traces.jsonl
export ADMIN_KEY=change-me
```

## Run the Application

Start the FastAPI server:

```bash
uvicorn agent_app:app --host 127.0.0.1 --port 8003
```

Open the API documentation:

http://127.0.0.1:8003/docs

## API Endpoints

### 1. Chat

**POST** `/chat`

Send a customer message to the AI agent.

Example:

```bash
curl -X POST http://127.0.0.1:8003/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer demo-token" \
  -d '{"message":"Can I return my order A101?"}'
```

### 2. Approve Refund

**POST** `/admin/approve/{order_id}`

Approve a pending refund request.

Example:

```bash
curl -X POST http://127.0.0.1:8003/admin/approve/A101 \
  -H "X-Admin-Key: change-me"
```

## Evaluation

Run the evaluation tests:

```bash
python eval_agent.py
```

Generate an evaluation report:

```bash
python report.py
```

The evaluation examines:

- Tool selection
- Refund request behavior
- Unauthorized order access
- Agent execution traces
- Token usage
- Response latency

## Docker

Build the Docker image:

```bash
docker build -t support-agent .
```

Run the container:

```bash
docker run --network host \
  -e AGENT_MODEL=llama3.2:3b \
  -e ADMIN_KEY=change-me \
  support-agent
```

Note: This example assumes Ollama is running on the host machine and the Docker container uses host networking. For production, configure networking, persistent storage, and API authentication appropriately.

## Security Considerations

- Customers should only access their own orders.
- Refund requests require human approval.
- Admin endpoints require a separate key.
- Environment variables should be used for secrets.
- Database files and trace logs should not be committed to Git.
- Customer messages and traces may contain sensitive information and should be protected.

## Current Limitations

- Uses a local Ollama model.
- Uses SQLite for demonstration purposes.
- Authentication uses a demo token and should be replaced with production authentication.
- Refund approval updates the application database; it does not transfer money.
- The project is a learning and demonstration system, not a production-ready customer support platform.

## Future Improvements

- Fine-tune the model using LoRA.
- Add preference optimization using DPO.
- Improve agent evaluation.
- Add authentication and role-based access control.
- Add production database support.
- Deploy the application to a cloud server.
- Improve monitoring and observability.

## Author

**Himanshu Kumar**

GitHub: https://github.com/himanshukumarpalaiml

---

*Built as part of my AI Engineer learning journey.*
