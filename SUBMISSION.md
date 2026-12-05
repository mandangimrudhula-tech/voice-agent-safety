\# Yubi Engineering Campus Challenge - Submission



\*\*Problem Number \& Title:\*\* Problem 4 - AI Voice Agent Safety \& Invariant Verification



\*\*Candidate Name:\*\* Mandangi Mrudhula



\*\*Institution \& Roll Identifier:\*\* VIT-AP University - 23BCE20061



GitHub Repository Link: https://github.com/mandangimrudhula-tech/voice-agent-safety
Target Commit Hash: Frozen SHA will be provided separately to the campus coordinator.

\## 1. Problem Definition



AI voice agents may produce misleading, unsafe, privacy-violating, or policy-non-compliant responses. This project implements a monitoring and invariant-verification framework that analyzes conversation transcripts, identifies potential safety violations, stores supporting evidence, and enables human review.



\## 2. Solution Approach



The system accepts conversation transcripts through a REST API. It validates and preprocesses the input, applies rule-based and semantic detection, combines the findings, and stores the results in PostgreSQL.



\*\*User flow:\*\*

1\. Submit a conversation transcript through the API.

2\. Validate the call structure and preprocess the messages.

3\. Analyze agent responses using rule-based patterns and semantic similarity.

4\. Combine findings, assign categories and severity, and retain supporting evidence.

5\. Store the results and review them through the Streamlit dashboard.

6\. Search, filter, inspect flagged calls, and export violation records as CSV.



The hybrid approach combines explainable pattern matching with semantic detection. Its trade-offs include possible false positives, missed violations, and dependence on detection patterns and semantic examples.



\## 3. User Interface Design



The Streamlit dashboard provides call statistics, flagged-call counts, violation analytics, severity summaries, recent calls, individual call details, search and filters, and CSV export. It supports human review of potentially unsafe conversations.



\## 4. System Architecture \& Technical Approach



The application uses Python, FastAPI, PostgreSQL, Sentence Transformers, Streamlit, and Docker Compose.



The processing pipeline consists of input validation, text preprocessing, rule-based detection, semantic similarity analysis, result merging, database persistence, and dashboard visualization.



The semantic detector uses the `all-MiniLM-L6-v2` model and cosine similarity. The rule engine uses regular expressions and sentence-scoped negation handling. Findings from both detectors are combined by category, with rule-based findings taking precedence when both identify the same category.



PostgreSQL stores call and violation records. A primary key on call identifiers prevents duplicate persisted call records.



\## 5. Invariants, Concurrency \& Edge Conditions



The implementation validates required call fields and message structure, handles empty or malformed transcripts, distinguishes safe-refusal contexts, and preserves call-to-violation relationships through database constraints.



Automated tests cover preprocessing, detection behavior, semantic edge cases, API behavior, duplicate calls, and concurrent processing. The verified test suite completed with \*\*52 passing tests\*\*. Concurrent tests also checked consistent results across multiple worker configurations.



\## 6. Empirical Benchmarks \& Performance Metrics



A sequential benchmark of 2,000 repeated calls recorded:



\- Average latency: 14.52 ms

\- P50 latency: 12.77 ms

\- P95 latency: 26.87 ms

\- P99 latency: 32.83 ms

\- Throughput: 68.85 calls/second



A manually authored adversarial evaluation set achieved 20/20 correct call-level classifications. One case had an additional category-level detection. These results apply only to the small, manually constructed evaluation set and do not establish real-world accuracy.



Benchmarks were conducted locally on Windows using Python 3.14. Detection timings excluded database and network latency. Model initialization was excluded from per-call latency measurements.



\## 7. Trade-Off Analysis \& Scalability Limits



The current implementation is a working prototype and does not demonstrate production capacity for 100,000 daily calls. Concurrent benchmarks showed increasing latency and decreasing throughput at higher thread counts, indicating that the current execution approach needs further optimization.



At larger scale, distributed queues, multiple detection workers, database connection pooling, horizontal scaling, and centralized monitoring would be needed.



The current system analyzes text transcripts rather than raw audio. Semantic similarity also cannot independently verify factual claims against authoritative sources. These are acknowledged limitations and opportunities for future development.



\## 8. AI Assistance Audit Log



ChatGPT (OpenAI) was used for development guidance, debugging, code assistance, test design, and documentation.



An initial detection approach using simple patterns and negation handling produced false positives and missed adversarial variations, including one-time-code requests and safe-refusal contexts. Adversarial testing exposed these weaknesses. The implementation was subsequently improved using broader detection patterns, sentence-scoped negation, and safe-refusal span handling. The changes were checked using automated tests and a manually authored adversarial evaluation set.



All reported metrics describe the tested local implementation and evaluation data, not production performance.
