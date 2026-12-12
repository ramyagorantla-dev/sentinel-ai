# Sentinel AI — Final Project Presentation

## 1. Sentinel AI
- Intelligent cybersecurity threat investigation and response assistant
- Local-first React + FastAPI + Ollama/Qwen architecture
- **Project focus:** AI agent with tools + RAG + measured evaluation
- Presenter: [Add name(s)]

## 2. Problem and research question
- Analysts must triage emails, URLs, logs, and incident notes across separate tools.
- Generic chat can sound confident without evidence or context.
- **Question:** Can bounded tools and local RAG make a first-pass investigation more traceable and useful?
- Human analyst remains responsible for decisions.

## 3. System architecture
- React SOC console → FastAPI service → coordinator and specialized tools
- Ollama runs Qwen 2.5 locally; embeddings feed ChromaDB or SQLite fallback.
- SQLite stores investigations, incidents, and audit events.
- See `docs/architecture.mmd` for the complete diagram.

## 4. RAG pipeline
- Upload searchable PDF/TXT/Markdown/CSV
- Extract text → 900-character chunks with 120-character overlap
- Embed with local Ollama embedding model (Sentence Transformers fallback)
- Retrieve top passages → include source names in the assistant prompt and response
- Compare identical evaluation cases with and without retrieval

## 5. Agent and tools
- User request → model planner → allowlisted tool selection
- Tools: email analysis, URL checks, log analysis, knowledge retrieval, threat analysis
- Observe outputs → coordinator summarizes severity, evidence, and next steps
- Deterministic route hints recover when the model is unavailable
- No shell execution, link fetching, or automatic containment

## 6. Prompting and safeguards
- Security-analysis system prompt and JSON response contract
- Submitted content and retrieved documents treated as untrusted
- Pydantic schema validation; malformed outputs are rejected and labeled
- Optional environment-configured API bearer token; restricted CORS origins
- Analyst review required; local hosting still needs host access controls

## 7. Evaluation design
- 24 synthetic manually labeled cases; 12 malicious and 12 benign
- Includes context-sensitive attacks and hard negatives quoting suspicious language
- Metrics: accuracy, precision, recall, F1, JSON validity, latency, fallback count, RAG context coverage
- Dataset is for development, not a representative production benchmark

## 8. Measured development result
- Ollama was not available in the checked environment; these are fallback results, not Qwen results.
- Baseline and RAG fallback: Accuracy **37.5%**, Precision **28.6%**, Recall **16.7%**, F1 **21.1%**
- JSON validity: **N/A** (no model output)
- Equal scores do not establish that RAG is ineffective; the model comparison must be rerun with Ollama.

## 9. Failure analysis
- Miss: payment destination change without known keyword trigger (P02)
- False alarm: benign awareness training quoting a phishing phrase (B03)
- Limitation: syntax-based URL checks lack live domain reputation
- Limitation: synthetic set is small and manually authored
- Lesson: a working pipeline is not evidence of model quality

## 10. Demo and takeaways
- Run phishing and suspicious-log scenarios
- Upload `docs/incident_response_playbook.md`, ask a cited RAG question
- Ask the agent to inspect both an email and URL; show selected tools
- Save an incident, change status, and export the PDF report
- Rerun Evaluation Lab after Qwen is available; report actual LLM and fallback separately

## 11. Responsible use and future work
- Never use the system as an autonomous response system
- Protect host, uploaded incident data, tokens, and vector store
- Add blinded external test data, prompt-injection tests, and citation-faithfulness checks
- Add SSO/RBAC/tenant isolation and operational monitoring before client deployment

## 12. References
- Lewis et al. (2020), Retrieval-Augmented Generation, NeurIPS
- Yao et al. (2022), ReAct, arXiv:2210.03629
- Yang et al. (2024), Qwen2.5 Technical Report, arXiv:2412.15115
- NIST SP 800-61 Rev. 3 (2025)
