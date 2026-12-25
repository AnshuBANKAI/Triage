"""Load fake logs and runbooks. Safe to rerun. Use --dry-run to skip the database."""
import os, pathlib, random, sys, uuid
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAILURES = [
    ("payment-service", "ERR_GATEWAY_504", "Upstream payment provider timed out after 3000ms"),
    ("order-service", "ERR_DB_POOL_EXHAUSTED", "No free connection in pool (size=20)"),
    ("auth-service", "ERR_TOKEN_NOT_YET_VALID", "JWT iat is 42s in the future"),
    ("inventory-service", "ERR_LOCK_TIMEOUT", "Lock wait timeout on stock row"),
] + [('report-service', 'ERR_DISK_FULL', 'No space left on device'), ('notify-service', 'ERR_CERT_EXPIRED', 'certificate has expired'), ('email-service', 'ERR_RATE_LIMITED', 'Provider returned 429'), ('image-service', 'ERR_OOM_KILLED', 'Container killed, memory limit 512Mi'), ('catalog-service', 'ERR_CACHE_UNAVAILABLE', 'Redis connection refused'), ('shipping-service', 'ERR_QUEUE_BACKLOG', 'Consumer lag above 10000'), ('search-service', 'ERR_INDEX_STALE', 'Last index refresh over 6h ago'), ('gateway-service', 'ERR_DNS_LOOKUP', 'getaddrinfo failed for upstream'), ('profile-service', 'ERR_COLUMN_MISSING', 'column does not exist'), ('media-service', 'ERR_STORAGE_DENIED', 'AccessDenied on PutObject'), ('pricing-service', 'ERR_FX_FEED_STALE', 'Exchange rates older than 24h')]

def make_logs(seed=7):
    r = random.Random(seed)
    now = datetime.now(timezone.utc)
    rows = []
    for i in range(3000):
        service, code, msg = r.choice(FAILURES)
        if i % 4:  # 3 of 4 lines are healthy noise
            code, msg = None, "Request completed"
        trace = uuid.UUID(int=r.getrandbits(128)).hex[:16]
        rows.append((now - timedelta(minutes=r.randint(0, 1440)), service, code, trace, msg))
    return rows

def make_chunks():
    chunks = []
    for path in sorted((ROOT / "runbooks").glob("*.md")):
        head, *sections = path.read_text().split("\n## ")
        title = head.lstrip("# ").strip()
        for s in sections:
            name, body = s.split("\n", 1)
            chunks.append((title, name.strip(), body.strip()))
    return chunks

def main():
    logs, chunks = make_logs(), make_chunks()
    if "--dry-run" not in sys.argv:
        import psycopg
        with psycopg.connect(os.getenv("DATABASE_URL") or f"postgresql://triage:triage_local_only@{os.getenv('DB_HOST', '127.0.0.1')}:5432/triage") as conn:
            cur = conn.cursor()
            cur.execute("TRUNCATE app_logs, runbook_chunks RESTART IDENTITY")
            cur.executemany("INSERT INTO app_logs (ts,service,error_code,trace_id,message) VALUES (%s,%s,%s,%s,%s)", logs)
            cur.executemany("INSERT INTO runbook_chunks (doc_title,section,content) VALUES (%s,%s,%s)", chunks)
    print(f"{len(logs)} log rows, {len(chunks)} runbook chunks")

if __name__ == "__main__":
    main()
