import json, numpy as np
rows = [json.loads(l) for l in open("traces.jsonl")]
sec = [r["seconds"] for r in rows]
print("requests:", len(rows))
print("p50 / p95 seconds:", np.percentile(sec, 50), np.percentile(sec, 95))
print("avg tool calls:", np.mean([len(r["trace"]) for r in rows]))
print("unfinished:", sum(r["answer"].startswith("I couldn't finish") for r in rows))
print("avg tokens in/out:", np.mean([r.get("in", 0) for r in rows]), np.mean([r.get("out", 0) for r in rows]))