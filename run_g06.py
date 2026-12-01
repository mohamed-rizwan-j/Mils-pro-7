"""Run the 13 document and 5 schema questions and save g06_answers.json."""
from __future__ import annotations

import json
import os
from pathlib import Path

from src import rag, schema_index

QUESTIONS = {
    "s1": "How many days of sick leave does an employee get each year?",
    "s2": "What is the daily per diem for international travel?",
    "s3": "How many days a week can an employee in an office role work from home?",
    "s4": "How long is the probation period for new employees?",
    "s5": "Within how many days of delivery can a customer return damaged goods?",
    "s6": "How often must employees change their passwords?",
    "m1": "An employee spends 4 days abroad on a sales trip. What is their total international per diem, and within how many days must they submit the expense claim?",
    "m2": "How many days of paid leave (annual plus sick) does an employee get in a year, and how many days a week can they work from home?",
    "m3": "What is the notice period during probation, and how long does probation last?",
    "m4": "How many days of credit does a wholesale customer get, and how many days do they have to return damaged goods?",
    "u1": "What is the salary of the managing director?",
    "u2": "What is the share price of Kaveri Exports today?",
    "u3": "How many employees work at the Coimbatore head office?",
}

SCHEMA_QUESTIONS = {
    "t1": "Which region earned the most revenue in 2024?",
    "t2": "Which product sold the most units?",
    "t3": "How many customers are there in each segment?",
    "t4": "Which sales head looks after the most customers?",
    "t5": "What was the revenue for each product category in 2025?",
}


def main() -> int:
    output_path = Path(__file__).resolve().parent / "g06_answers.json"
    documents, schema = [], []
    model_name = os.getenv("LLM_MODEL", "UNAVAILABLE")
    try:
        from src.llm_client import LLMClient
        client = LLMClient()
        model_name = str(getattr(client, "model", model_name))
        assistant = rag.DocAssistant(client)
    except Exception as exc:
        assistant = None
        llm_error = f"{type(exc).__name__}: {exc}"
    else:
        llm_error = None

    # Rebuild deterministically on each full assignment run.
    try:
        chunks = rag.build()
        print(f"Indexed {chunks} chunks from {len({c.source for c in rag.load()[1]})} documents.")
    except Exception as exc:
        print(f"Document index build failed: {type(exc).__name__}: {exc}")
        assistant = None
        llm_error = f"Document index unavailable: {type(exc).__name__}: {exc}"

    for qid, question in QUESTIONS.items():
        if assistant is None:
            record = {"id": qid, "question": question, "execution_error": llm_error}
        else:
            try:
                record = {"id": qid, "question": question, **assistant.query(question)}
            except Exception as exc:
                record = {"id": qid, "question": question,
                          "execution_error": f"{type(exc).__name__}: {exc}"}
        documents.append(record)
        print(qid, record.get("execution_error", record.get("answer", "")))

    for qid, question in SCHEMA_QUESTIONS.items():
        try:
            tables = schema_index.retrieve_tables(question)
            schema.append({"id": qid, "question": question, "tables": tables})
        except Exception as exc:
            schema.append({"id": qid, "question": question,
                           "execution_error": f"{type(exc).__name__}: {exc}"})
        print(qid, schema[-1].get("execution_error", schema[-1].get("tables")))

    register = os.getenv("REGISTER", "YOUR-REGISTER (please provide)")
    payload = {"register": register, "model": model_name,
               "answers": documents, "schema_retrieval": schema}
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if not any("execution_error" in row for row in documents + schema) else 1


if __name__ == "__main__":
    raise SystemExit(main())
