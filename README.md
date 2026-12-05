\# AI Voice Agent Safety Monitoring \& Invariant Verification System



\## Problem Statement

\*\*Problem 4 â€“ AI Voice Agent Safety \& Invariant Verification\*\*



\## Project Overview

An AI-assisted monitoring system designed to analyze AI voice-agent conversation transcripts, identify potential policy violations, record evidence, and support human review through a centralized dashboard.



The system combines rule-based pattern detection and semantic similarity analysis to identify potentially unsafe agent responses.



\*\*Important:\*\* The current implementation analyzes text transcripts. Audio capture and speech-to-text transcription are outside the current implementation scope.



\## Key Features

\- Hybrid rule-based and semantic violation detection.

\- Six policy categories:

&#x20; - False Guarantees

&#x20; - Misleading Information

&#x20; - Privacy Violation

&#x20; - Inappropriate Responses

&#x20; - Policy Non-Compliance

&#x20; - Unsafe Recommendations

\- Violation severity, evidence, confidence, and review status.

\- FastAPI endpoints for transcript analysis and retrieving results.

\- PostgreSQL persistence for calls and violations.

\- Streamlit dashboard with analytics, filtering, call details, and CSV export.

\- Duplicate-call protection and input validation.

\- Automated unit, API, edge-case, and concurrency tests.

\- Performance and adversarial evaluation scripts.



\## Technology Stack

\- Python

\- FastAPI and Uvicorn

\- Sentence Transformers

\- PostgreSQL and Psycopg

\- Streamlit and Plotly

\- Pandas

\- Pytest

\- Docker and Docker Compose



\## Project Structure



```text

yubi-voice-safety/

â”œâ”€â”€ src/

â”‚   â”œâ”€â”€ api/

â”‚   â”œâ”€â”€ core/

â”‚   â”œâ”€â”€ database/

â”‚   â””â”€â”€ services/

â”œâ”€â”€ tests/

â”œâ”€â”€ dashboard/

â”œâ”€â”€ data/

â”‚   â”œâ”€â”€ raw/

â”‚   â””â”€â”€ processed/

â”œâ”€â”€ scripts/

â”œâ”€â”€ docs/

â”‚   â”œâ”€â”€ performance\_results.md

â”‚   â””â”€â”€ concurrency\_results.md

â”œâ”€â”€ dashboard.py

â”œâ”€â”€ Dockerfile

â”œâ”€â”€ docker-compose.yml

â”œâ”€â”€ requirements.txt

â”œâ”€â”€ .dockerignore

â”œâ”€â”€ .gitignore

â”œâ”€â”€ .env.example

â”œâ”€â”€ README.md

â””â”€â”€ SUBMISSION.md

```



\## Prerequisites

\- Python 3.14

\- PostgreSQL

\- Docker Desktop (for containerized deployment)



\## Configuration



Create a local `.env` file using `.env.example` as a template.



Configure the following variables:



```env

DB\_HOST=localhost

DB\_PORT=5432

DB\_NAME=your\_database\_name

DB\_USER=your\_database\_user

DB\_PASSWORD=your\_database\_password

```



Never commit `.env` or actual database credentials.



The PostgreSQL database must contain the `calls` and `violations` tables used by the application.



\## Run with Docker Compose



From the project root:



```bash

docker compose up -d

```



Access the services:



\- API: http://localhost:8000

\- API documentation: http://localhost:8000/docs

\- Health check: http://localhost:8000/health

\- Dashboard: http://localhost:8501



Stop the services:



```bash

docker compose down

```



The Docker Compose configuration expects PostgreSQL to be accessible from the host through `host.docker.internal`.



\## Run Tests



Activate the Python virtual environment and run:



```bash

python -m pytest -v

```



The verified test run completed with \*\*52 passing tests\*\*.



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | API information |

| GET | `/health` | Service health |

| GET | `/calls` | Retrieve recent calls |

| GET | `/calls/{call\_id}/violations` | Retrieve violations for a call |

| GET | `/dashboard/stats` | Retrieve dashboard statistics |

| POST | `/analyze` | Analyze a conversation transcript |



\## Evaluation and Benchmarking



The repository includes scripts for:

\- Dataset preparation and validation.

\- Rule-based and semantic detector evaluation.

\- Adversarial test evaluation.

\- Sequential performance benchmarking.

\- Concurrent workload benchmarking.



Benchmark reports are available in `docs/`.



The adversarial evaluation achieved 20/20 correct call-level classifications on a manually authored set of 20 examples. This is a small development evaluation and should not be interpreted as production accuracy or proof of generalization.



The performance benchmarks use repeated sample inputs and a local environment. They do not establish production-scale capacity for 100,000 calls per day.



\## Current Limitations

\- Accepts text transcripts rather than raw audio.

\- Semantic similarity is not a substitute for authoritative fact verification.

\- Evaluation datasets are limited and partly manually authored.

\- Concurrent benchmark throughput decreases as worker count increases.

\- Production deployment, large-scale distributed processing, and calibrated detection metrics require further validation.



\## Future Enhancements

\- Integrate speech-to-text transcription.

\- Add authoritative knowledge sources for fact verification.

\- Improve detection calibration using larger labeled datasets.

\- Introduce distributed queues and horizontally scalable workers.

\- Add authentication, access control, and production monitoring.



\## Project Objective

To provide a maintainable and extensible safety-monitoring framework that helps audit AI voice-agent interactions, identify potentially unsafe behavior, and support human oversight.
