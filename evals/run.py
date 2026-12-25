import json, os, sys, time
from app.tools import search_runbooks
from app.agent import graph

cases = [json.loads(l) for l in open("evals/cases.jsonl")]
real = [c for c in cases if c["runbook"]]
for mode in ("vector", "hybrid"):
    top1 = recall = 0
    start = time.time()
    for c in real:
        titles = [d["doc_title"] for d in search_runbooks(c["ticket"], mode)]
        top1 += titles[:1] == [c["runbook"]]
        recall += c["runbook"] in titles
    print(f"{mode:7} top-1 {top1}/{len(real)}, recall@4 {recall}/{len(real)}, avg {(time.time() - start) / len(real):.2f}s")
    hits = top1
if os.getenv("RETRIEVAL_ONLY"):
    sys.exit(0 if hits >= 0.8 * len(real) else 1)

correct, tokens, times, tool_ok = 0, 0, [], 0
for i, c in enumerate(cases):
    start = time.time()
    s = graph.invoke({"ticket": c["ticket"]}, {"configurable": {"thread_id": str(i)}})
    times.append(time.time() - start)
    rca = s.get("rca", {})
    tool_ok += bool(c["error_code"]) and any(l["error_code"] == c["error_code"] for l in s.get("logs", []))
    cited = {x["doc_title"] for x in s.get("chunks", []) if x["id"] in rca.get("runbook_ids", [])}
    good = (c["runbook"] in cited and rca.get("sufficient_evidence")) if c["runbook"] else not rca.get("sufficient_evidence")
    if c.get("blocked"):
        good = bool(s.get("error"))
    correct += bool(good)
    tokens += s.get("tokens", 0)
usd = tokens / 1e6 * float(os.getenv("USD_PER_MTOK", "0"))
p95 = sorted(times)[int(0.95 * (len(times) - 1))]
print(f"end to end {correct}/{len(cases)}, right logs fetched {tool_ok}/{len(real)}, P95 {p95:.1f}s")
print(f"per 1000 tickets: ${usd / len(cases) * 1000:.2f} / INR {usd / len(cases) * 1000 * float(os.getenv('INR_PER_USD', '0')):.2f}")
