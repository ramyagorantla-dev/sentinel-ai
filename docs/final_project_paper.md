# Sentinel AI: An LLM-Powered Cybersecurity Threat Investigation and Response Assistant

**Final project paper**  
**Student/team:** [Add name(s)]  
**Course:** [Add course]  
**Date:** December 2026

## Abstract

Security analysts routinely triage suspicious messages, authentication events, URLs, and incident notes while consulting response procedures. Sentinel AI is a local-first investigation assistant that combines a Qwen model served by Ollama, deterministic analysis tools, and retrieval-augmented generation (RAG). A React interface calls a FastAPI service that routes requests to phishing, URL, log, and knowledge-retrieval tools; the service stores investigations and audit events in SQLite, with ChromaDB available for persistent document vectors. Structured prompts request bounded JSON output, and schema validation rejects malformed model responses. The project includes a 24-case synthetic labeled dataset and compares classification with no retrieved context against classification with retrieved context. In the available development environment Ollama was unavailable, so the measured smoke result came from the deterministic fallback: 37.5% accuracy, 28.6% precision, 16.7% recall, and 21.1% F1; JSON validity is not applicable. These weak results are useful evidence of failure modes, not proof of model quality. A Qwen-backed experiment remains necessary before making claims about LLM effectiveness. The system is a human-reviewed educational aid and does not perform automated containment.

## 1. Introduction and problem statement

Security operations teams receive heterogeneous evidence: email text, links, identity logs, endpoint alerts, and internal playbooks. An analyst must connect these sources, identify uncertainty, and choose response steps. A conventional dashboard can display alerts but cannot explain them; a general-purpose chatbot can produce fluent advice without grounding it in local evidence.

The project asks: **Can a local open-weight language model, combined with bounded tools and a small RAG pipeline, help an analyst produce a more useful first-pass investigation while making evidence and limitations visible?** The goal is not autonomous incident response. The system keeps deterministic URL and log checks separate from model interpretation, exposes retrieved source names, shows selected agent tools, and requires an analyst to verify recommendations.

This project primarily demonstrates the **AI Agent with Tools** and **RAG System** topics. The evaluation lab compares the same classification cases with and without retrieved context. An open model is selected so the core workflow can run without a paid model API. The implementation uses Qwen 2.5 through Ollama; the project does not claim a model result when that runtime is unavailable.

## 2. Background and related work

Retrieval-augmented generation combines parametric model knowledge with passages retrieved from an external corpus. Lewis et al. describe RAG as a way to supply non-parametric knowledge at generation time and evaluate knowledge-intensive NLP tasks [1]. Sentinel AI follows that high-level flow: extract document text, split it into overlapping passages, embed and store passages, retrieve relevant passages, and include them in the assistant prompt. The current app uses a small local corpus; its RAG performance must be measured rather than assumed.

Tool-using agents extend generation by selecting and executing actions. ReAct interleaves model reasoning with actions and observations, allowing a model to interact with external sources [2]. Sentinel AI uses a coordinator that proposes a constrained tool set, executes allowlisted analysis functions, and synthesizes their results. The project intentionally avoids shell execution, arbitrary code, or automatic containment.

Qwen 2.5 is an open-weight model family with instruction-tuned variants [3]. The app calls the local Ollama chat API and an embedding endpoint; Ollama documents chat and embedding interfaces for local models [4]. ChromaDB provides a persistent local collection interface used by the RAG path [5]. These components are interchangeable only when embedding dimensionality and collection configuration remain consistent; changing embedding providers requires rebuilding or migrating the vector collection.

Incident guidance is informed by NIST SP 800-61 Rev. 3, which places incident response within broader cybersecurity risk management and the CSF 2.0 lifecycle [6]. The application treats model output as analyst support and does not replace an organization's incident process.

## 3. System architecture and design

The interface is React with Vite, Tailwind CSS, Recharts, Lucide, and Framer Motion. It calls a same-origin `/api` proxy to FastAPI. The API validates request sizes, optionally checks a bearer token from the environment, and restricts development CORS origins. Threat and phishing analysis combine structured LLM prompts with a clearly named deterministic fallback. URL checks inspect URL syntax and selected suspicious patterns without fetching the destination. Log analysis parses common CSV fields and text lines, then correlates repeated sources and failed attempts. The coordinator asks the model to choose from an allowlist and adds deterministic routing signals as a recovery path.

The knowledge path extracts text from PDF, TXT, Markdown, and CSV files, chunks it to 900 characters with 120-character overlap, embeds passages with Ollama or Sentence Transformers, and stores them in ChromaDB or a SQLite fallback. The assistant includes retrieved passages and source labels in its prompt. SQLite stores investigations, incidents, document chunks for fallback mode, and audit events. The evaluation endpoint loads the checked-in labels and reports per-case outcomes. The report endpoint builds a downloadable PDF.

See `docs/architecture.mmd` for the source architecture diagram. The diagram is also included in the generated paper PDF.

## 4. Data and methodology

### 4.1 Data

The evaluation set at `data/evaluation_dataset.json` has 24 synthetic cases: 12 malicious and 12 benign. It includes phishing, business email compromise, malware delivery, account compromise, OAuth abuse, MFA fatigue, data exfiltration, routine notices, training examples, and benign authentication events. It is manually authored for the course demo and is not an externally validated or representative dataset. Five curated Markdown references under `docs/knowledge_base/` are automatically chunked and indexed on first knowledge-base use; they cover phishing, identity and authentication, endpoint/ransomware, URLs/network, and evidence/incident response. Each includes links to primary NIST, CISA, or MITRE guidance. Users may add local response playbooks through the upload workflow.

### 4.2 Prompts and model configuration

The application uses a low-temperature Qwen chat prompt, requests JSON, and separates the system instruction from submitted evidence. Prompts explicitly call user content and retrieved passages untrusted. The coordinator is restricted to named tools. A Pydantic schema checks severity, confidence range, summary, indicators, and response steps before accepting an analysis result. Invalid responses are replaced by a labeled fallback; they are not counted as valid model output in the evaluator.

Default configuration is `qwen2.5:7b` for chat and `nomic-embed-text` for embeddings, configurable with environment variables. The model is run locally by Ollama; no hosted model key is required. Hardware and exact Ollama/model versions should be recorded for a final model run because latency and output quality depend on local resources.

### 4.3 Experimental conditions and metrics

The evaluation endpoint runs two conditions over the same cases: baseline classification without retrieved text and RAG classification with the top two retrieved passages when available. It validates result IDs, Boolean classifications, confidence values, and reason fields. The reported measures are accuracy, precision, recall, F1, JSON validity, response latency, fallback count, and RAG context coverage. Definitions and reproduction steps are in `docs/evaluation_protocol.md`.

## 5. Implementation

The app separates tool behavior from model synthesis. URL checks are deterministic and never follow a link. Log checks can identify repeated source IPs, failed authentication counts, and users with repeated failures followed by success. Email and incident text use a structured analysis prompt. The agent receives an allowlist of five tools: email analysis, URL analysis, log analysis, knowledge retrieval, and threat analysis. Tool results are shown in the UI before the analyst saves an investigation.

For reliability, the API validates uploaded file types and size, validates incident fields, records analysis duration and severity, and writes incident status changes to the audit table. `SENTINEL_API_TOKEN` can protect data routes; health is left public for readiness checks. Production mode refuses to start without a token. This is a single shared-token safeguard for a classroom deployment, not a substitute for enterprise SSO, role-based access, or tenant isolation.

## 6. Evaluation and results

### 6.1 Development smoke result

The available development environment did not have an Ollama model running. The API therefore evaluated the deterministic fallback. This is reported separately and must not be attributed to Qwen.

| Condition | Execution mode | Accuracy | Precision | Recall | F1 | JSON validity |
|---|---|---:|---:|---:|---:|---|
| Baseline | Deterministic fallback | 0.375 | 0.286 | 0.167 | 0.211 | N/A |
| RAG | Deterministic fallback | 0.375 | 0.286 | 0.167 | 0.211 | N/A |

The fallback missed context-heavy attacks such as a payment-destination change (P02) and produced false positives on benign awareness text quoting phishing language (B03). The equal baseline and RAG scores are expected when there is no language model synthesizing retrieved context; they do **not** show that RAG has no value. In this run JSON validity is N/A because there was no LLM response to parse. The API integration tests passed for health, dashboard persistence, CSV log correlation, safe URL behavior, agent routing, knowledge upload and retrieval fallback, incident lifecycle, evaluation labeling, token enforcement, and PDF output.

### 6.2 Required model experiment

Before presenting an LLM quality claim, start Ollama, pull the documented models, index the sample playbook, and rerun the Evaluation Lab. Record the generated metrics and case table, including the exact model tag, environment, and any malformed or fallback cases. Run once more with an empty knowledge collection to isolate the RAG effect. The current smoke metrics are a transparent development result, not a completed Qwen benchmark.

## 7. Discussion and limitations

The architecture works as a demonstration of model prompting, tool selection, retrieval, structured output, and evaluation. Deterministic checks make the demo usable when Ollama is offline, but the measured fallback recall is poor. URL checks are syntax heuristics, not a reputation service. Log parsing is not a SIEM correlation engine and does not yet model time windows, geographic baselines, or organization-specific event schemas. The synthetic dataset is small and manually authored. RAG quality depends on corpus quality, embedding consistency, chunk boundaries, and retrieval relevance. The app has no multi-user tenant model, no independent evaluator, and no calibrated confidence estimate. A successful HTTP response is not evidence that an investigation conclusion is correct.

Future work should add a blinded, independently labeled test set; compare several suitable open models on the same cases; capture hardware and memory; evaluate prompt-injection failures; add retrieval precision and citation faithfulness metrics; and use a measured approval workflow for response actions. A production client release also needs SSO, per-tenant authorization, encryption and retention policies, observability, backups, and a deployment threat model.

## 8. Responsible AI, privacy, and security

The intended use is analyst assistance. The app does not execute a containment action or visit a submitted URL. Uploaded documents and analysis summaries are stored locally in SQLite or ChromaDB; operators must control access to the host and define retention before using real incident data. A local model reduces third-party transmission but does not eliminate privacy or host-security risk.

Untrusted email, logs, and retrieved passages can contain prompt-injection instructions. Prompt wording and schema validation reduce some failure modes but do not guarantee resistance. The analyst must inspect sources and evidence before acting. The optional API token is a single shared bearer secret, should be generated and stored outside source control, and is not enterprise identity management. Do not expose the development server directly to a public network.

## 9. Conclusion

Sentinel AI implements a local-first, tool-using security investigation workflow with RAG, a conversational assistant, structured responses, persistent incident records, and a reproducible labeled evaluation path. The smoke test demonstrates both useful plumbing and important failures: the offline heuristic scored poorly, and no claim about Qwen or RAG quality is justified until the model experiment is run. This distinction is central to the project: system functionality must be separated from evidence that the system is good. The next step is to run the documented Ollama comparison on the target computer and revise the results section with measured outcomes.

## References

1. P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” *NeurIPS*, 2020. https://arxiv.org/abs/2005.11401
2. S. Yao et al., “ReAct: Synergizing Reasoning and Acting in Language Models,” 2022. https://arxiv.org/abs/2210.03629
3. A. Yang et al., “Qwen2.5 Technical Report,” 2024. https://arxiv.org/abs/2412.15115
4. Ollama, “Embeddings and API documentation.” https://github.com/ollama/ollama/blob/main/docs/capabilities/embeddings.mdx
5. Chroma, “Persistent Python client and collections documentation.” https://github.com/chroma-core/chroma/blob/main/docs/mintlify/reference/python/client.mdx
6. NIST, *SP 800-61 Rev. 3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management*, 2025. https://csrc.nist.gov/pubs/sp/800/61/r3/final
