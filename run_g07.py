"""Midstone 7: the SQL conversation, a retriever check, and the three research runs.

    python run_g07.py sql        # writes g07_sql_chat.json
    python run_g07.py rag        # one question through the LangChain retriever chain
    python run_g07.py research   # writes traces/r1.json .. r3.json (+ agent_history.db)
"""
import json
import os
import sys

REGISTER = os.getenv("REGISTER", "YOUR-REGISTER")

TURNS = {
    "t1": "What was the total revenue from customers in Germany in 2024?",
    "t2": "And in 2023?",
    "t3": "Which product earned the most from them that year?",
}
TASKS = {
    "r1": "Research vector databases and compare three approaches, citing sources.",
    "r2": "What is retrieval-augmented generation, and who introduced it? Cite sources.",
    "r3": "What are the main export markets for Indian spices? Cite sources.",
}
R2_EVIDENCE_SEARCHES = [
    "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks original paper authors 2020",
    '"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" authors Sebastian Riedel Tim Rocktaschel',
]


def sql():
    from src.sql_chain import SqlChain
    chain = SqlChain()
    turns = []
    for tid, q in TURNS.items():
        out = chain.ask(q)
        print(tid, out["answer_value"], "|", out["sql"])
        turns.append({"id": tid, **{k: out[k] for k in ("question", "sql", "answer_value", "answer", "tables")}})
    with open("g07_sql_chat.json", "w", encoding="utf-8") as f:
        json.dump({"register": REGISTER, "turns": turns}, f, indent=2, default=str)


def rag():
    from src.retriever import rag_chain
    print(json.dumps(rag_chain()("How many days of sick leave do I get?"), indent=2))


def research(use_mcp=False, names=None):
    from src.agent import ResearchAgent, validate_trace
    from src.config import ROOT
    agent = ResearchAgent(use_mcp=use_mcp)
    trace_dir = ROOT / "traces"
    trace_dir.mkdir(exist_ok=True)
    register = os.getenv("REGISTER", "")
    failures = []
    for rid, task in TASKS.items():
        if names and rid not in names:
            continue
        try:
            seeds = R2_EVIDENCE_SEARCHES if rid == "r2" else None
            run = agent.run(task, register, seed_search_queries=seeds)
            validate_trace(run)
        except Exception as exc:
            failures.append(rid)
            print(rid, "incomplete:", str(exc))
            continue
        print(rid, [s["tool"] for s in run["trace"]], len(run["sources"]), "sources")
        with open(trace_dir / f"{rid}.json", "w", encoding="utf-8") as f:
            json.dump(run, f, indent=2, ensure_ascii=False)
    if failures:
        raise RuntimeError("No validated traces were written for: " + ", ".join(failures))


def research_r2():
    """Run only r2 with the required original-paper author searches; preserve r1/r3."""
    from src.agent import ResearchAgent, validate_trace
    from src.config import ROOT
    register = os.getenv("REGISTER", "")
    run = ResearchAgent().run(TASKS["r2"], register, seed_search_queries=R2_EVIDENCE_SEARCHES)
    validate_trace(run)
    path = ROOT / "traces" / "r2.json"
    path.parent.mkdir(exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)
    print("r2", [s["tool"] for s in run["trace"]], len(run["sources"]), "sources", len(run["report"].split()), "words")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "sql"
    {"sql": sql, "rag": rag, "research": research, "r2": research_r2}[what]()
