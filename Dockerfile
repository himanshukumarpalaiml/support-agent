FROM python:3.11-slim
WORKDIR /app
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install chromadb rank-bm25 sentence-transformers fastapi uvicorn requests
COPY retriever.py store.py agent.py agent_app.py ./
RUN python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; SentenceTransformer('all-MiniLM-L6-v2'); CrossEncoder('cross-encoder/ms-marco-MiniLM-L6-v2')"
RUN mkdir data
ENV HF_HUB_OFFLINE=1 SHOP_DB=/app/data/shop.db TRACE_FILE=/app/data/traces.jsonl
CMD ["uvicorn", "agent_app:app", "--host", "127.0.0.1", "--port", "8003"]