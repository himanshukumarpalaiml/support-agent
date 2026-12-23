import re
import chromadb
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder, SentenceTransformer

EMBED = "all-MiniLM-L6-v2"
RERANK = "cross-encoder/ms-marco-MiniLM-L6-v2"
STOP = set("""a an and are as at be by can do does for from get how i if in is it my of on or our
the there this that to we what when why will with you your about""".split())

def tokenize(s):
    toks = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", s.lower())
    return [t for t in toks if t not in STOP]

class Retriever:
    def __init__(self, chunks=None, persist_dir="chroma_store", name="docs", rebuild=False):
        self.embedder = SentenceTransformer(EMBED)
        self._reranker = None
        self.client = chromadb.PersistentClient(path=persist_dir)
        if rebuild:
            try:
                self.client.delete_collection(name)
            except Exception:
                pass
        self.col = self.client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
        self._state = ([], {}, None)                 # (chunks, by_id, bm25), always swapped as one tuple
        if chunks:
            self._upsert(chunks)
        self._reload()

    @property
    def chunks(self):
        return self._state[0]

    def sources(self):
        return sorted({c["source"] for c in self.chunks})

    def _upsert(self, chunks):
        E = self.embedder.encode([c["text"] for c in chunks], normalize_embeddings=True, batch_size=32)
        self.col.upsert(ids=[c["id"] for c in chunks], embeddings=E.tolist(),
                        documents=[c["text"] for c in chunks],
                        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks])

    def _reload(self):
        got = self.col.get(include=["documents", "metadatas"])
        chunks = [{"id": i, "text": d, "source": m["source"], "page": m["page"]}
                  for i, d, m in zip(got["ids"], got["documents"], got["metadatas"])]
        bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks]) if chunks else None
        self._state = (chunks, {c["id"]: c for c in chunks}, bm25)

    def replace_source(self, source, chunks):
        self.col.delete(where={"source": source})    # drop the old version of this file, if any
        self._upsert(chunks)
        self._reload()
    def remove_source(self, source):
        self.col.delete(where={"source": source})
        self._reload()
    @property
    def reranker(self):
        if self._reranker is None:
            self._reranker = CrossEncoder(RERANK)
        return self._reranker

    def dense(self, q, k=10):
        n = self.col.count()
        if n == 0:
            return []
        qe = self.embedder.encode(q, normalize_embeddings=True).tolist()
        r = self.col.query(query_embeddings=[qe], n_results=min(k, n))
        return [(i, 1 - d) for i, d in zip(r["ids"][0], r["distances"][0])]

    def keyword(self, q, k=10):
        chunks, _, bm25 = self._state
        if bm25 is None:
            return []
        s = bm25.get_scores(tokenize(q))
        top = np.argsort(-s)[:k]
        return [(chunks[i]["id"], float(s[i])) for i in top if s[i] > 0]

    def hybrid(self, q, k=10, pool=20, rrf_k=60):
        lists = [[i for i, _ in self.dense(q, pool)], [i for i, _ in self.keyword(q, pool)]]
        score = {}
        for lst in lists:
            for rank, i in enumerate(lst, start=1):
                score[i] = score.get(i, 0) + 1 / (rrf_k + rank)
        return sorted(score.items(), key=lambda x: -x[1])[:k]

    def search(self, q, mode="hybrid_rerank", k=5, pool=20):
        by_id = self._state[1]
        if mode == "dense":
            hits = self.dense(q, k)
        elif mode == "keyword":
            hits = self.keyword(q, k)
        elif mode == "hybrid":
            hits = self.hybrid(q, k, pool)
        elif mode == "hybrid_rerank":
            cand = [i for i, _ in self.hybrid(q, pool, pool) if i in by_id]
            if not cand:
                return []
            scores = self.reranker.predict([(q, by_id[i]["text"]) for i in cand])
            hits = sorted(zip(cand, map(float, scores)), key=lambda x: -x[1])[:k]
        else:
            raise ValueError(mode)
        return [{**by_id[i], "score": s} for i, s in hits if i in by_id]