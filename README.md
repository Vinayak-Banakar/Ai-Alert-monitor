# 🚨 AI Alert Monitor: AI-Powered Alert & Deployment Monitor

[![CI/CD](https://github.com/Vinayak-Banakar/Ai-Alert-monitor/actions/workflows/deploy.yml/badge.svg)](https://github.com/Vinayak-Banakar/Ai-Alert-monitor/actions)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC)
![AWS](https://img.shields.io/badge/Cloud-AWS%20EC2-FF9900)
![Prometheus](https://img.shields.io/badge/Monitoring-Prometheus-E6522C)
![Grafana](https://img.shields.io/badge/Dashboards-Grafana-F46800)

An end-to-end **DevOps + AIOps** project. A FastAPI service is built, tested, security-scanned and deployed to **AWS EC2** by **GitHub Actions**. **Prometheus** scrapes its metrics and **Alertmanager** routes alerts back to the app, which calls the **Gemini API** to produce a plain-English summary, probable cause and suggested fix for every incident.

> **Problem it solves:** On-call engineers lose time reading raw alert payloads. This project closes the loop: **detect → alert → AI triage → actionable summary**.

---

## 📌 Table of Contents
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Screenshots](#-screenshots)
- [Project Structure](#-project-structure)
- [API Endpoints](#-api-endpoints)
- [Monitoring & Alert Rules](#-monitoring--alert-rules)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Run Locally](#-run-locally-windows--linux--mac)
- [Deploy to AWS](#-deploy-to-aws)
- [Live Alert Demo](#-live-alert-demo)
- [Security Notes](#-security-notes)
- [Challenges & Lessons Learned](#-challenges--lessons-learned)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## ✨ Features

- **FastAPI service** with `/health`, `/metrics` (Prometheus format) and `/alert-webhook`
- **AI incident triage:** Gemini summarizes each alert and suggests cause and fix, with a graceful fallback if the API is unavailable
- **Full observability stack:** Prometheus + Alertmanager + Grafana, all provisioned as code
- **Pre-built Grafana dashboard:** uptime, request rate, 5xx error rate, p95 latency
- **Three alert rules:** `AppDown`, `HighErrorRate`, `HighLatency`
- **Infrastructure as Code** with Terraform (EC2, security group, IAM, S3 remote state)
- **CI/CD with GitHub Actions:** lint, test, scan, build, push, deploy
- **DevSecOps:** Trivy image scanning in the pipeline
- **Failure simulation** endpoint to trigger alerts on demand
- **SRE command-center frontend** dashboard served alongside the API
- **Bash automation:** deploy, health-check and cleanup scripts

---

## 🏗 Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|git push| GH[GitHub Repo]
    GH --> GHA[GitHub Actions]
    GHA -->|lint + pytest| GHA
    GHA -->|Trivy scan| GHA
    GHA -->|build + push image| DH[(Docker Hub)]
    GHA -->|SSH deploy| EC2

    subgraph EC2[AWS EC2 - Docker Compose]
        APP[FastAPI App :8000]
        PROM[Prometheus :9090]
        AM[Alertmanager :9093]
        GRAF[Grafana :3000]
    end

    PROM -->|scrape /metrics| APP
    PROM -->|fires alerts| AM
    AM -->|POST /alert-webhook| APP
    APP -->|alert payload| GEM[Gemini API]
    GEM -->|summary, cause, fix| APP
    GRAF -->|queries| PROM
    TF[Terraform] -.->|provisions| EC2
```

**Flow:** Code push → CI/CD → containers on EC2 → Prometheus detects an issue → Alertmanager calls the app → Gemini explains the incident → engineer gets an actionable summary.

---

## 🧰 Tech Stack

| Layer | Tools |
|---|---|
| Application | Python 3.12, FastAPI, prometheus-client |
| AI | Google Gemini (`google-genai` SDK) |
| Containers | Docker, Docker Compose (multi-stage build, memory limits) |
| CI/CD | GitHub Actions, flake8, pytest, Trivy |
| IaC | Terraform (AWS provider, S3 remote state) |
| Cloud | AWS EC2 (Free Tier), IAM, Security Groups |
| Monitoring | Prometheus v3.16.0, Alertmanager v0.35.1, Grafana 13.2.7 (provisioned) |
| Scripting | Bash |
| Registry | Docker Hub |

---

## 📸 Screenshots

### CI/CD pipeline (GitHub Actions)
Every push runs **Lint → Test → Scan → Build → Deploy**. The first runs failed on config and lint errors; later runs are green.

![GitHub Actions](/docs/screenshots
/Screenshot 2026-12-02 180840.png)

### Grafana dashboard
Auto-provisioned dashboard showing service uptime, request rate per endpoint, 5xx error rate and p95 latency.

![Grafana Dashboard](docs/screenshots/Screenshot_2026-12-02_180840.png)

### Application running on EC2
![App Root](docs/screenshots/Screenshot_2026-12-02_182130.png)

### Prometheus targets
Both the app (`app:8000`) and Prometheus itself are scraped and **UP**.

![Prometheus Targets](docs/screenshots/Screenshot_2026-12-02_182000.png)

### Prometheus alert rules
Three rules loaded. `HighLatency` shown in **PENDING** state while latency exceeded the threshold.

![Prometheus Alerts](docs/screenshots/Screenshot_2026-12-02_181909.png)

### Docker images (local build)
The application image is built from the multi-stage `Dockerfile`, and the monitoring stack runs on pinned versions of the official images.

![Docker Images](docs/screenshots/1796216686549_image.png)

| Image | Tag | Size |
|---|---|---|
| `vinayak0910/ai-alert-monitor` | `local` | ~308 MB |
| `prom/prometheus` | `v3.16.0` | ~389 MB |
| `prom/alertmanager` | `v0.35.1` | ~133 MB |
| `grafana/grafana` | `13.2.7` | ~1.95 GB |

### Alertmanager
![Alertmanager](docs/screenshots/Screenshot_2026-12-02_182106.png)

### SRE command-center frontend
<!-- Add after the frontend loads: ![Frontend](docs/screenshots/YOUR_FRONTEND_SCREENSHOT.png) -->

---

## 📁 Project Structure

```
ai-alert-monitor/
├── .github/workflows/deploy.yml     # CI/CD pipeline
├── app/
│   ├── main.py                      # FastAPI endpoints
│   ├── ai_summarizer.py             # Gemini integration
│   └── requirements.txt
├── tests/test_main.py               # Pytest tests (Gemini mocked)
├── monitoring/
│   ├── prometheus/                  # prometheus.yml, alert_rules.yml
│   ├── alertmanager/alertmanager.yml
│   └── grafana/provisioning/        # datasource + dashboard JSON
├── infra/                           # Terraform (backend, main, variables, outputs)
├── scripts/                         # deploy.sh, health_check.sh, cleanup.sh
├── k8s/                             # Kubernetes manifests (roadmap)
├── docs/screenshots/                # README images
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service info |
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |
| POST | `/alert-webhook` | Receives Alertmanager alerts, returns an AI summary |
| GET | `/simulate-error` | Returns HTTP 500 to trigger error-rate alerts (demo) |

---

## 📊 Monitoring & Alert Rules

| Alert | Fires when | Purpose |
|---|---|---|
| `AppDown` | App target is unreachable | Detect outages |
| `HighErrorRate` | 5xx responses exceed the threshold | Detect failing releases |
| `HighLatency` | p95 latency exceeds the threshold | Detect slow responses |

Grafana panels: **Service Uptime**, **HTTP Request Rate (per endpoint)**, **5xx Error Rate (%)**, **p95 Latency (s)**.

---

## 🔄 CI/CD Pipeline

Workflow: `.github/workflows/deploy.yml`

1. **Lint:** flake8
2. **Test:** pytest (Gemini API mocked)
3. **Build:** Docker image
4. **Scan:** Trivy vulnerability scan
5. **Push:** image to Docker Hub
6. **Deploy:** SSH to EC2, pull the new image, restart containers
7. **Verify:** health check after deploy

**Required GitHub Secrets** (adjust names to match your workflow):

| Secret | Purpose |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub login |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `EC2_HOST` | EC2 public IP |
| `EC2_SSH_KEY` | Private key for SSH deploy |
| `GEMINI_API_KEY` | Gemini API key |

---

## 💻 Run Locally (Windows / Linux / Mac)

**Prerequisites:** Docker Desktop, Git, a [Gemini API key](https://aistudio.google.com/).

```bash
git clone https://github.com/Vinayak-Banakar/Ai-Alert-monitor.git
cd Ai-Alert-monitor

# PowerShell: Copy-Item .env.example .env   |   Linux/Mac: cp .env.example .env
# Edit .env and set GEMINI_API_KEY

docker compose up -d --build
docker compose ps
```

| Service | URL |
|---|---|
| App | http://localhost:8000 |
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |
| Grafana | http://localhost:3000 |

Run the tests:

```bash
pip install -r app/requirements.txt pytest flake8
flake8 app tests
pytest -v
```

---

## ☁️ Deploy to AWS

```bash
cd infra
terraform init
terraform plan
terraform apply
```

1. Terraform creates the EC2 instance, security group, IAM role and key pair (state in S3).
2. Add the GitHub Secrets listed above.
3. Push to `main`. GitHub Actions builds the image and deploys it to EC2.

**Tear down to avoid charges:**

```bash
terraform destroy
```

---

## 🎬 Live Alert Demo

1. Open Grafana and confirm the service shows **UP**.
2. Generate errors:
   ```bash
   for i in $(seq 1 30); do curl -s http://<EC2_PUBLIC_IP>:8000/simulate-error > /dev/null; done
   ```
3. Watch the 5xx panel rise in Grafana.
4. In Prometheus → **Alerts**, the rule moves **PENDING → FIRING**.
5. Alertmanager forwards the alert to `/alert-webhook`.
6. The app logs the **Gemini-generated summary, probable cause and fix**.

---

## 🔐 Security Notes

- Secrets live in `.env` (local) and GitHub Secrets (CI). Nothing is hardcoded.
- `.env`, `*.pem` and `terraform.tfstate` are in `.gitignore`.
- Trivy scans the image on every pipeline run.
- Restrict the SSH rule (port 22) to your own IP.
- For production, put Grafana/Prometheus/Alertmanager behind a VPN or reverse proxy with auth instead of exposing ports 3000/9090/9093 publicly.

---

## 🧠 Challenges & Lessons Learned

- **Pipeline failures:** the first runs failed on workflow configuration and flake8 lint errors in `ai_summarizer.py`. Fixed with proper linting rules and iterative commits.
- **Memory limits on a 1 GB instance:** set container memory caps and swap so four containers fit on Free Tier.
- **Container networking:** Alertmanager must call the app by its Compose service name, not `localhost`.
- **Windows line endings:** forced LF for shell scripts so they run correctly on Linux.
- **AI resilience:** the webhook never crashes when the Gemini API fails or the key is missing.

---

## 🗺 Roadmap

- [x] FastAPI + Prometheus metrics
- [x] Grafana provisioning and alert rules
- [x] GitHub Actions CI/CD with Trivy
- [x] Terraform on AWS EC2
- [x] AI alert summaries with Gemini
- [ ] SRE command-center frontend (live alert feed)
- [ ] Kubernetes (kind) deployment with Helm and HPA
- [ ] Slack/Email notifications
- [ ] HTTPS with a reverse proxy

---

## 👤 Author

**Vinayak Banakar**: DevOps / Cloud Operations
- GitHub: [Vinayak-Banakar](https://github.com/Vinayak-Banakar)
- LinkedIn: [vinayak-banakar](https://linkedin.com/in/vinayak-banakar-075a0031a)
- Docker Hub: [vinayak0910](https://hub.docker.com/u/vinayak0910)

⭐ If you found this useful, consider giving the repo a star.
