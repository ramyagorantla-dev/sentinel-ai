# Sentinel AI

**A local-first AI assistant for cybersecurity threat investigation.**

Sentinel AI helps a security analyst triage suspicious emails, links, login logs and incident notes. It pairs a local language model (Qwen 2.5 on Ollama) with deterministic security checks, a tool-using agent and retrieval-augmented generation (RAG) over NIST, CISA and MITRE guidance. Everything runs on one laptop: no cloud API, no API keys, and no data leaves the device.

> Designed and built by **[Ramya Gorantla](https://github.com/ramyagorantla-dev)** as a Master's in Computer Science final project at Rowan University.

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-qwen2.5%3A7b-000000)
![Python](https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/API%20tests-13%20passing-2E9E6A)

---

## What it does

| Workspace | What the analyst gets |
| --- | --- |
| **AI Threat Analyzer / Phishing Detector** | Severity, confidence, indicators and response steps for an email or incident, as schema-validated JSON |
| **URL Analyzer** | Checks for brand impersonation, lookalike characters (`paypaI` vs `paypal`), punycode and non-ASCII hosts, IP literals, shorteners and credential paths. The link is **never visited** |
| **Log Intelligence** | Upload CSV/TXT login logs; flags repeated failures and failures followed by a success from the same source |
| **AI Assistant** | Answers grounded in the knowledge base, with numbered source citations |
| **Agent Workspace** | A coordinator that picks which tools to run (email, URL, log, knowledge retrieval) and combines their findings |
| **Incident Copilot** | Saves results as incidents with Open / Investigating / Resolved status and an audit trail |
| **Evaluation Lab** | Runs 24 labeled cases with and without RAG; reports accuracy, precision, recall, F1, JSON validity, latency and fallback count |
| **Reports** | Downloads a PDF investigation report |

## Architecture

```mermaid
flowchart LR
    A[Analyst] --> UI[React web app<br/>Vite · Tailwind]
    UI -->|/api| API[FastAPI service<br/>validation · token auth · audit log]
    API --> C{Agent coordinator<br/>fixed tool allowlist}
    C --> T1[Email analysis]
    C --> T2[URL inspection]
    C --> T3[Log analysis]
    C --> T4[RAG retrieval]
    T1 & T2 & T3 --> LLM[Ollama<br/>qwen2.5:7b]
    T4 --> V[(ChromaDB<br/>playbook vectors)]
    V -.embeddings.- E[nomic-embed-text]
    API --> DB[(SQLite<br/>investigations · incidents · audit)]
```

**Design principle: detect with code, explain with the model.** Deterministic checks produce the evidence; the model interprets it. Every result shows which engine produced it, so a rule-based fallback is never presented as an AI answer.

### How RAG works

1. Five curated playbooks in `docs/knowledge_base/` (phishing, identity attacks, endpoint and ransomware, URL and network, incident response) are indexed on first use. Analysts can upload more PDF, Markdown, TXT or CSV files.
2. Text is split into 900-character chunks with 120-character overlap.
3. Chunks are embedded with `nomic-embed-text` and stored in ChromaDB (SQLite fallback).
4. The two most relevant chunks are added to the prompt as labeled, untrusted context.
5. Answers cite their sources with relevance scores.

### Safeguards

- **Structured output:** a Pydantic schema validates severity, confidence (0–1), summary, indicators and steps. Invalid model output falls back to clearly labeled rules.
- **Prompt-injection awareness:** emails, logs and retrieved passages are marked as untrusted data in every prompt.
- **Bounded agent:** no shell access, no arbitrary code, no URL fetching, no automatic containment.
- **Access control:** optional bearer token (`SENTINEL_API_TOKEN`); production mode refuses to start without one. CORS is restricted to the local app.
- **Human in the loop:** an analyst reviews every result before it becomes an incident.

## Example: Microsoft 365 credential phishing

Input: *"Urgent: Your Microsoft 365 account will be disabled today. Verify immediately: http://microsoft-security-check.ru/login. Enter your password to keep access."*

| Field | Result |
| --- | --- |
| Engine | Ollama · qwen2.5:7b |
| Severity | **High** · 85% confidence |
| Indicators | Suspicious URL, request for immediate password verification, threat of account disablement, official-sounding but unverified domain |
| Next steps | Do not click the link or enter details; visit the official Microsoft 365 sign-in page directly; report the message to the security team |

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React 18, Vite, Tailwind CSS, Recharts, Framer Motion, Lucide |
| Backend | FastAPI, Pydantic, Uvicorn, httpx, ReportLab |
| AI | Ollama with `qwen2.5:7b` (chat) and `nomic-embed-text` (embeddings) |
| Retrieval | ChromaDB, with SQLite and Sentence Transformers fallbacks |
| Storage | SQLite |
| Testing | pytest + FastAPI TestClient |

## Run it locally

**Requirements:** Node.js 20+, Python 3.10–3.12, [Ollama](https://ollama.com), about 8 GB of free RAM for the 7B model.

```bash
git clone https://github.com/ramyagorantla-dev/sentinel-ai.git
cd sentinel-ai

ollama pull qwen2.5:7b
ollama pull nomic-embed-text

python -m venv .venv
# macOS / Linux
.venv/bin/python -m pip install -r backend/requirements.txt
# Windows (PowerShell)
.venv\Scripts\python -m pip install -r backend\requirements.txt

npm install
npm run dev
```

Open **http://127.0.0.1:5173**. `npm run dev` starts Ollama if needed, the API on port 8000 and the web app on port 5173. The sidebar's **System status** shows whether the model is connected; **Check & connect** retries. API docs are at http://127.0.0.1:8000/docs.

<details>
<summary>Troubleshooting</summary>

- **`chroma-hnswlib` fails to build on Windows:** ChromaDB's prebuilt Windows packages stop at Python 3.12. Use Python 3.12, or install everything except `chromadb`; the app then stores vectors in SQLite automatically and the Knowledge Base page shows "SQLite fallback".
- **Sidebar says "Unavailable · fallback":** Ollama isn't running or the model isn't pulled. Run `ollama list` to check.
- **`ECONNREFUSED 127.0.0.1:8000`:** the API didn't start. Look at the `[api]` lines in the terminal; usually a missing package or port 8000 already in use.
- **Slow first answer:** the model loads into memory on first use; later answers are faster.
</details>

### Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama server address |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Chat model |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Embedding model |
| `SENTINEL_API_TOKEN` | *(unset)* | Enables bearer-token protection on data routes |
| `SENTINEL_ENV` | `development` | Set to `production` to require a token |

## Try it

Open **Demo Center** (or **Launch demo** on the Overview page) for five ready-made scenarios: a credential-theft email, a legitimate vendor notice, a suspicious login burst, a RAG question and an agent investigation. `data/demo_logs.csv` is a sample log file for Log Intelligence.

## Evaluation

The Evaluation Lab runs `data/evaluation_dataset.json`: 24 hand-written cases (12 malicious, 12 benign, including hard negatives such as security-awareness training that quotes phishing language). Each case is sent to the model on its own, twice (without and with retrieved context), and the per-case table marks any case where the model did not answer ("Fallback used").

The first recorded run happened with Ollama unreachable, so it measured only the rule-based fallback: **37.5% accuracy, 28.6% precision, 16.7% recall, 21.1% F1**. That run is useful as a baseline: the rules missed context-heavy attacks such as a supplier payment-detail change, and flagged a training email that quoted phishing phrases. Those are the gaps the model and RAG are meant to close. A full Qwen-backed benchmark is the next step; the method is in [`docs/evaluation_protocol.md`](docs/evaluation_protocol.md).

## Tests

```bash
.venv/bin/python -m pip install -r backend/requirements-dev.txt
.venv/bin/python -m pytest
```

On Windows, if ChromaDB can't be installed, install only the test runner: `.venv\Scripts\python -m pip install pytest`, then `.venv\Scripts\python -m pytest`.

13 API tests cover health checks, dashboard persistence, log correlation, URL checks (including lookalike domains), safe URL handling, multi-tool agent routing, cited knowledge retrieval, the incident lifecycle with audit entries, evaluation labeling, PDF output, token enforcement, JSON error responses and normalization of model output. The model is mocked off, so tests run without Ollama.

## Project structure

```
backend/            FastAPI service (main.py) and Python requirements
src/                React app (App.jsx)
data/               Evaluation dataset and sample logs
docs/
  knowledge_base/   Five playbooks indexed for RAG
  final_project_paper.md, evaluation_protocol.md, demo_script.md, architecture.mmd
scripts/dev-all.mjs Starts Ollama, the API and the web app together
tests/              API test suite
```

## Limitations

- The evaluation set is small and synthetic, so it tests the pipeline rather than real-world accuracy.
- URL checks are text heuristics, not a reputation service. They do not check domain age, certificates or threat feeds.
- Log analysis is not a SIEM and does not yet model time windows or location baselines.
- Model confidence values are not calibrated probabilities.
- The bearer token is a single shared secret for a classroom deployment, not enterprise identity management. Do not expose the development server to a public network.

Sentinel AI is an educational decision aid. It never takes containment actions, and every finding should be reviewed by an analyst.

## Author

**Ramya Gorantla** · [GitHub](https://github.com/ramyagorantla-dev)

Designed, built and evaluated Sentinel AI end to end: the FastAPI backend and agent coordinator, the RAG pipeline, the deterministic security checks, the React interface, the evaluation lab and the test suite.

## References

- Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), NeurIPS 2020
- Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629), 2022
- Qwen Team, [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115), 2024
- NIST, [SP 800-61 Rev. 3: Incident Response Recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final), 2025
- CISA and NCSC, [Phishing Guidance: Stopping the Attack Cycle at Phase One](https://www.cisa.gov/resources-tools/resources/phishing-guidance-stopping-attack-cycle-phase-one)
- MITRE, [ATT&CK Enterprise Matrix](https://attack.mitre.org/matrices/enterprise/)
