# Evaluation protocol

## Purpose

Sentinel AI is evaluated on security-message classification with and without retrieved context. The benchmark is a small, synthetic, manually labeled development set. It is intended to reveal implementation errors and failure modes, not to estimate operational SOC accuracy.

## Dataset

`data/evaluation_dataset.json` contains 24 cases: 12 labeled malicious and 12 benign. Categories include phishing, business email compromise, malware delivery, account compromise, OAuth abuse, MFA fatigue, data exfiltration, identity notices, routine payments, training examples, and legitimate authentication events. The set deliberately includes hard negatives that quote suspicious words in benign contexts.

The set is synthetic, has no external provenance, and is small. Do not present it as a representative real-world benchmark. Future evaluation should add independently labeled, permissioned incidents, split by source and time, and a blinded holdout.

## Conditions

- **Baseline:** Ask the configured Ollama model to classify each case without reference documents.
- **RAG:** Use the same case and prompt contract, adding the top two retrieved passages from the currently indexed knowledge base.
- **Fallback:** If Ollama is unavailable, score the deterministic heuristic separately and report JSON validity as N/A. The fallback must never be presented as an LLM result.

The API sends one structured batch request per condition. It validates IDs, Boolean labels, confidence values, and reason fields. Missing or malformed items are marked as fallback cases and included in the JSON-validity denominator.

## Metrics

- Accuracy = (TP + TN) / N
- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1 = harmonic mean of precision and recall
- JSON validity = valid schema-conforming model outputs / N; N/A when no model response exists
- Latency = total condition response time and latency per case
- RAG context coverage = cases with at least one retrieved passage / N

## Reproduction

1. Install the documented Python dependencies and start Ollama.
2. Pull `qwen2.5:7b` and `nomic-embed-text` or set model environment variables.
3. Upload `docs/incident_response_playbook.md` in the Knowledge Base.
4. Run the Evaluation Lab, save the metrics and case-level table, then repeat with an empty knowledge base.
5. Record model tag, Ollama version, hardware, model availability, dataset hash, retrieval coverage, latency, and failures in the final paper.

## Current development result

The checked-in smoke run used the deterministic fallback because Ollama was not reachable. It achieved 37.5% accuracy, 28.6% precision, 16.7% recall, and 21.1% F1 on the 24-case set in both modes. JSON validity is N/A. This is evidence that the simple keyword heuristic misses context-heavy attacks and false-alarms on quoted examples; it is not a result for Qwen. A valid final model comparison requires rerunning with Ollama available.
