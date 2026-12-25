import functools, os, psycopg
from psycopg.rows import dict_row
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

HOST = os.getenv("DB_HOST", "127.0.0.1")
READ = os.getenv("DATABASE_READ_URL") or f"postgresql://log_reader:reader_local_only@{HOST}:5432/triage"
ADMIN = os.getenv("DATABASE_URL") or f"postgresql://triage:triage_local_only@{HOST}:5432/triage"

@functools.cache
def embedder(): return TextEmbedding("BAAI/bge-small-en-v1.5")
@functools.cache
def reranker(): return TextCrossEncoder("BAAI/bge-reranker-base")

def vec(text): return str(next(iter(embedder().embed([text]))).tolist())

def index():
    with psycopg.connect(ADMIN) as c:
        for i, t, s, body in c.execute("SELECT id,doc_title,section,content FROM runbook_chunks").fetchall():
            c.execute("UPDATE runbook_chunks SET embedding=%s::vector WHERE id=%s", (vec(f"{t} {s} {body}"), i))

def query(sql, args):
    with psycopg.connect(READ, row_factory=dict_row) as c:
        return c.execute(sql, args).fetchall()

def search_runbooks(text: str, mode: str = "hybrid") -> list[dict]:
    """Return the 4 most relevant runbook chunks."""
    cols = "id,doc_title,section,content"
    dense = query(f"SELECT {cols} FROM runbook_chunks ORDER BY embedding <=> %s::vector LIMIT 20", (vec(text),))
    if mode == "vector":
        return dense[:4]
    words = query(f"""SELECT {cols} FROM runbook_chunks,
        to_tsquery('english', replace(plainto_tsquery('english', %s)::text, '&', '|')) q
        WHERE tsv @@ q ORDER BY ts_rank(tsv, q) DESC LIMIT 20""", (text,))
    scores, docs = {}, {}
    for ranked in (dense, words):  # Reciprocal Rank Fusion
        for rank, d in enumerate(ranked):
            docs[d["id"]] = d
            scores[d["id"]] = scores.get(d["id"], 0) + 1 / (60 + rank + 1)
    top = [docs[i] for i in sorted(scores, key=scores.get, reverse=True)[:20]]
    if not top: return []
    ranks = reranker().rerank(text, [f'{d["doc_title"]}. {d["content"]}' for d in top])
    return [d for _, d in sorted(zip(ranks, top), key=lambda p: p[0], reverse=True)][:4]

def query_error_logs(error_codes: list[str] = [], trace_ids: list[str] = [], services: list[str] = []) -> list[dict]:
    """Read-only lookup by error code, trace ID or service: last 24h, at most 50 rows."""
    return query("""SELECT ts::text AS ts,service,error_code,trace_id,message FROM app_logs
        WHERE ts > now() - interval '24 hours' AND (error_code = ANY(%s::text[])
          OR trace_id = ANY(%s::text[]) OR (service = ANY(%s::text[]) AND error_code IS NOT NULL))
        ORDER BY app_logs.ts DESC LIMIT 50""", (error_codes, trace_ids, services))
