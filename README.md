# Sentinel AI

Sentinel AI is a local-first cybersecurity investigation demo built with React, Vite, Tailwind CSS, Framer Motion, Recharts and FastAPI. It combines deterministic security checks with Ollama structured generation, local embeddings and a persistent ChromaDB knowledge store.

## Features

- Live SOC dashboard, investigation analytics, severity distribution and recent analysis queue
- Threat and phishing analysis with schema-constrained LLM output and heuristic fallback
- URL inspection with deterministic hostname and link checks (the app does not visit submitted URLs)
- CSV/TXT log upload and authentication anomaly analysis
- PDF, Markdown and text knowledge ingestion, chunking, embeddings, vector retrieval and source citations
- Conversational assistant with recent conversation context
- Dynamic coordinator that chooses email, URL, log and knowledge retrieval tools
- SQLite-backed investigations, incident status management and audit events
- 24-case labeled evaluation sample with per-case error display, accuracy, precision, recall, F1, JSON validity, latency and fallback accounting
- Direct PDF report download with findings and response steps
- Optional environment-configured API bearer token and restricted development CORS
- Five presentation scenarios in the Demo Center

## Requirements

- Node.js 20+ and npm
- Python 3.10+
- Ollama (optional for the deterministic demo; required for genuine local LLM responses)
- 8 GB RAM recommended for `qwen2.5:7b`; a smaller Ollama model can be configured

## VS Code setup

1. Open this folder in VS Code.
2. In one terminal, create and activate a virtual environment, then install the API packages:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```

   On Windows PowerShell use `.venv\Scripts\Activate.ps1`.

3. Install Ollama, then pull the chat and embedding models once:

   ```bash
   ollama pull qwen2.5:7b
   ollama pull nomic-embed-text
   ```

   `npm run dev` checks whether Ollama is already running and starts `ollama serve` when needed. Ollama must be installed and available on your PATH. Set `OLLAMA_URL`, `OLLAMA_MODEL` or `OLLAMA_EMBED_MODEL` in your environment to use other local model names. No API keys are used.

4. Start both services from the project root:

   ```bash
   npm run dev
   ```

   This starts Ollama if needed, FastAPI on `127.0.0.1:8000` and Vite on `127.0.0.1:5173`. Keep this terminal open while using the app; press Ctrl+C to stop the services started by this command. The script uses the project's `.venv` automatically when present.

   You can also run the services separately if preferred. Start the backend with the virtual environment activated:

   ```bash
   uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```

   Then run `npm run dev:web` in another terminal. Install frontend packages first with `npm install` if they are not installed yet. `npm run dev:web` starts only Vite and will show proxy errors unless the API is already running.

5. Open `http://127.0.0.1:5173`. Use **System status → Check & connect** to recheck the API and start Ollama if its local service is not running. This does not install or download a missing model. API documentation is at `http://127.0.0.1:8000/docs`.

If Vite reports `http proxy error` or `ECONNREFUSED 127.0.0.1:8000`, the API process did not start or exited. Check the `[api]` output in the `npm run dev` terminal; common causes are missing Python packages or an occupied port 8000. Install the API requirements in `.venv` and rerun `npm run dev`.

## API access control

For a private local demo, the API binds to localhost and no token is required. To enable the shared bearer-token safeguard, set `SENTINEL_API_TOKEN` in the shell before launching. The app's **SA** button prompts for that token and stores it in the current browser's local storage. Set `SENTINEL_ENV=production` to make startup fail when the token is missing. Never commit a token. This is a single shared secret for a classroom/demo deployment; production clients still need SSO, user roles, tenant isolation, a managed secret store, and deployment-level network controls.

## Tests and submission files

Install test dependencies and run the API regression suite:

```bash
.venv/bin/pip install -r backend/requirements-dev.txt
.venv/bin/python -m pytest
npm run build
```

Generate the editable Word paper and PowerPoint deck:

```bash
.venv/bin/python scripts/build_editable_submission.py
```

Generate the final paper PDF, presentation PDF, and source ZIP:

```bash
.venv/bin/python scripts/build_submission.py
```

Files are written to `submission/`. The paper clearly labels the observed offline fallback experiment; run the Evaluation Lab with Ollama available before claiming Qwen model results.

## RAG and local data

The Knowledge Base accepts searchable PDFs, Markdown, TXT and CSV files up to 15 MB. On first use it automatically indexes the five curated defensive references in `docs/knowledge_base/`: phishing triage, identity threats, endpoint/ransomware response, URL/network investigation, and evidence handling. These appear in the Knowledge Base list and are cited by the assistant. Add organization-specific policy or playbooks with the upload control. Ollama's `nomic-embed-text` endpoint supplies embeddings. ChromaDB persists uploaded vectors in `backend/data/chroma`; if vector storage is unavailable, the API stores chunks in SQLite and uses local embeddings or lexical retrieval. SQLite data is stored in `backend/data/sentinel.db`.

## Demonstration

Open **Demo Center** and load the five sample scenarios. Run the loaded phishing, legitimate email, log or agent prompts in their respective workspaces. Ask the assistant about password spraying, phishing evidence, suspicious endpoint activity, or containment; inspect the retrieved source citations. Run the Evaluation Lab to see actual locally measured metrics for the bundled labeled set. For reports, use **Reports → Download PDF report**.

The dashboard reads recorded analysis data from the API and displays an empty state until real analyses have been run. Ollama availability and deterministic fallback mode are shown separately. The synthetic evaluation set is not a production benchmark; see `docs/evaluation_protocol.md` and `docs/final_project_paper.md` for the methodology and current measured limitations.

## Notes

This project is an educational investigation aid, not an automated response system. It does not execute containment actions, follow URLs, or send content to hosted services. Review findings with an analyst before acting. For stronger privacy, keep Ollama bound to localhost and protect the API before exposing it to a network.
