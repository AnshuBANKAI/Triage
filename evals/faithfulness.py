import json, os
from deepeval.metrics import FaithfulnessMetric
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase
from app.agent import graph

judge = OllamaModel(model=os.getenv("JUDGE_MODEL", "llama3.1:8b"), base_url="http://localhost:11434")
metric = FaithfulnessMetric(model=judge)
scores = []
cases = [json.loads(l) for l in open("evals/cases.jsonl")]
for i, c in enumerate([c for c in cases if c["runbook"]][::3]):
    s = graph.invoke({"ticket": c["ticket"]}, {"configurable": {"thread_id": f"f{i}"}})
    metric.measure(LLMTestCase(input=c["ticket"], actual_output=s["rca"]["root_cause"],
        retrieval_context=[x["content"] for x in s["chunks"]] + [x["message"] for x in s["logs"][:15]]))
    scores.append(metric.score)
print(f"faithfulness: {sum(scores) / len(scores):.2f} over {len(scores)} cases")
