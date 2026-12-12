# Demonstration script (6–8 minutes)

## Before presenting

1. Run `npm run dev` from the project root. Wait until both Vite and Uvicorn report ready.
2. Start Ollama and verify the API health page reports the model as available. If it is unavailable, explicitly introduce the fallback demo and do not call fallback output an LLM response.
3. Pull `qwen2.5:7b` and `nomic-embed-text`; open the Knowledge Base and confirm the five bundled reference documents are indexed. Add the sample incident response playbook or approved organization-specific guidance if useful.
4. Open the Evaluation Lab before the talk if a model benchmark would take a long time. Save the exact result and hardware/model metadata.

## Flow

1. **Architecture (45 sec):** Explain the browser → FastAPI → coordinator/tool → local model flow. Point out local storage and the human-in-the-loop boundary.
2. **Phishing (60 sec):** Demo Center → load credential theft scenario → Phishing Detector → analyze. Show severity, indicators, confidence, model/fallback label, and response steps.
3. **URL (45 sec):** Inspect the suspicious URL. Explain that the app does not visit it; its checks are local heuristics, not a live reputation verdict.
4. **Logs (60 sec):** Load suspicious login burst. Show parsed record counts and source/user correlations. State the current supported formats and known limitations.
5. **RAG (90 sec):** Ask the assistant how to investigate password spraying or phishing with possible credential exposure. Show retrieved source citations. Ask an unrelated question and point out when the corpus has no matching evidence.
6. **Agent (60 sec):** Ask it to investigate a suspicious email and its URL. Show the selected tools, tool findings, and coordinator summary.
7. **Incident/report (45 sec):** Save an analysis as an incident, change status, then download the PDF report.
8. **Evaluation (90 sec):** Show baseline vs RAG metrics and case-level errors. Clearly state the model name, runtime availability, test-set size, and whether a fallback was used.

## Questions to be ready for

- Which data is synthetic and which documents were uploaded?
- What did the model do versus deterministic code?
- Why did the false positive/false negative occur?
- What happens when Ollama is unavailable or returns invalid JSON?
- How would authentication, tenant separation, and retention work in a real SOC?
- What evidence would be required before trusting the system for production?
