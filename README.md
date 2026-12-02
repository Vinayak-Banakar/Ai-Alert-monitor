🚨 AI Alert Monitor: AI-Powered Alert & Deployment Monitor
CI/CD Python Docker Terraform AWS Prometheus Grafana

An end-to-end DevOps + AIOps project. A FastAPI service is built, tested, security-scanned and deployed to AWS EC2 by GitHub Actions. Prometheus scrapes its metrics and Alertmanager routes alerts back to the app, which calls the Gemini API to produce a plain-English summary, probable cause and suggested fix for every incident.

Problem it solves: On-call engineers lose time reading raw alert payloads. This project closes the loop: detect → alert → AI triage → actionable summary.

📌 Table of Contents
Features
Architecture
Tech Stack
Screenshots
Project Structure
API Endpoints
Monitoring & Alert Rules
CI/CD Pipeline
Run Locally
Deploy to AWS
Live Alert Demo
Security Notes
Challenges & Lessons Learned
Roadmap
Author
✨ Features
FastAPI service with /health, /metrics (Prometheus format) and /alert-webhook
AI incident triage: Gemini summarizes each alert and suggests cause and fix, with a graceful fallback if the API is unavailable
Full observability stack: Prometheus + Alertmanager + Grafana, all provisioned as code
Pre-built Grafana dashboard: uptime, request rate, 5xx error rate, p95 latency
Three alert rules: AppDown, HighErrorRate, HighLatency
Infrastructure as Code with Terraform (EC2, security group, IAM, S3 remote state)
CI/CD with GitHub Actions: lint, test, scan, build, push, deploy
DevSecOps: Trivy image scanning in the pipeline
Failure simulation endpoint to trigger alerts on demand
SRE command-center frontend dashboard served alongside the API
Bash automation: deploy, health-check and cleanup scripts
🏗 Architecture

Flow: Code push → CI/CD → containers on EC2 → Prometheus detects an issue → Alertmanager calls the app → Gemini explains the incident → engineer gets an actionable summary.

🧰 Tech Stack
Layer	Tools
Application	Python 3.12, FastAPI, prometheus-client
AI	Google Gemini (google-genai SDK)
Containers	Docker, Docker Compose (multi-stage build, memory limits)
CI/CD	GitHub Actions, flake8, pytest, Trivy
IaC	Terraform (AWS provider, S3 remote state)
Cloud	AWS EC2 (Free Tier), IAM, Security Groups
Monitoring	Prometheus v3.16.0, Alertmanager v0.35.1, Grafana 13.2.7 (provisioned)
Scripting	Bash
Registry	Docker Hub
📸 Screenshots
CI/CD pipeline (GitHub Actions)
Every push runs Lint → Test → Scan → Build → Deploy. The first runs failed on config and lint errors; later runs are green.

GitHub Actions

Grafana dashboard
Auto-provisioned dashboard showing service uptime, request rate per endpoint, 5xx error rate and p95 latency.

Grafana Dashboard

Application running on EC2
App Root

Prometheus targets
Both the app (app:8000) and Prometheus itself are scraped and UP.

Prometheus Targets

Prometheus alert rules
Three rules loaded. HighLatency shown in PENDING state while latency exceeded the threshold.

Prometheus Alerts

Docker images (local build)
The application image is built from the multi-stage Dockerfile, and the monitoring stack runs on pinned versions of the official images.

Docker Images

Image	Tag	Size
vinayak0910/ai-alert-monitor	local	~308 MB
prom/prometheus	v3.16.0	~389 MB
prom/alertmanager	v0.35.1	~133 MB
grafana/grafana	13.2.7	~1.95 GB
Alertmanager
Alertmanager

SRE command-center frontend
📁 Project Structure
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
🔌 API Endpoints
Method	Endpoint	Purpose
GET	/	Service info
GET	/health	Health check
GET	/metrics	Prometheus metrics
POST	/alert-webhook	Receives Alertmanager alerts, returns an AI summary
GET	/simulate-error	Returns HTTP 500 to trigger error-rate alerts (demo)
📊 Monitoring & Alert Rules
Alert	Fires when	Purpose
AppDown	App target is unreachable	Detect outages
HighErrorRate	5xx responses exceed the threshold	Detect failing releases
HighLatency	p95 latency exceeds the threshold	Detect slow responses
Grafana panels: Service Uptime, HTTP Request Rate (per endpoint), 5xx Error Rate (%), p95 Latency (s).

🔄 CI/CD Pipeline
Workflow: .github/workflows/deploy.yml

Lint: flake8
Test: pytest (Gemini API mocked)
Build: Docker image
Scan: Trivy vulnerability scan
Push: image to Docker Hub
Deploy: SSH to EC2, pull the new image, restart containers
Verify: health check after deploy
Required GitHub Secrets (adjust names to match your workflow):

Secret	Purpose
DOCKERHUB_USERNAME	Docker Hub login
DOCKERHUB_TOKEN	Docker Hub access token
EC2_HOST	EC2 public IP
EC2_SSH_KEY	Private key for SSH deploy
GEMINI_API_KEY	Gemini API key
💻 Run Locally (Windows / Linux / Mac)
Prerequisites: Docker Desktop, Git, a Gemini API key.

git clone https://github.com/Vinayak-Banakar/Ai-Alert-monitor.git
cd Ai-Alert-monitor

# PowerShell: Copy-Item .env.example .env   |   Linux/Mac: cp .env.example .env
# Edit .env and set GEMINI_API_KEY

docker compose up -d --build
docker compose ps
Service	URL
App	http://localhost:8000
Prometheus	http://localhost:9090
Alertmanager	http://localhost:9093
Grafana	http://localhost:3000
Run the tests:

pip install -r app/requirements.txt pytest flake8
flake8 app tests
pytest -v
☁️ Deploy to AWS
cd infra
terraform init
terraform plan
terraform apply
Terraform creates the EC2 instance, security group, IAM role and key pair (state in S3).
Add the GitHub Secrets listed above.
Push to main. GitHub Actions builds the image and deploys it to EC2.
Tear down to avoid charges:

terraform destroy
🎬 Live Alert Demo
Open Grafana and confirm the service shows UP.
Generate errors:
for i in $(seq 1 30); do curl -s http://<EC2_PUBLIC_IP>:8000/simulate-error > /dev/null; done
Watch the 5xx panel rise in Grafana.
In Prometheus → Alerts, the rule moves PENDING → FIRING.
Alertmanager forwards the alert to /alert-webhook.
The app logs the Gemini-generated summary, probable cause and fix.
🔐 Security Notes
Secrets live in .env (local) and GitHub Secrets (CI). Nothing is hardcoded.
.env, *.pem and terraform.tfstate are in .gitignore.
Trivy scans the image on every pipeline run.
Restrict the SSH rule (port 22) to your own IP.
For production, put Grafana/Prometheus/Alertmanager behind a VPN or reverse proxy with auth instead of exposing ports 3000/9090/9093 publicly.
🧠 Challenges & Lessons Learned
Pipeline failures: the first runs failed on workflow configuration and flake8 lint errors in ai_summarizer.py. Fixed with proper linting rules and iterative commits.
Memory limits on a 1 GB instance: set container memory caps and swap so four containers fit on Free Tier.
Container networking: Alertmanager must call the app by its Compose service name, not localhost.
Windows line endings: forced LF for shell scripts so they run correctly on Linux.
AI resilience: the webhook never crashes when the Gemini API fails or the key is missing.
🗺 Roadmap
 FastAPI + Prometheus metrics
 Grafana provisioning and alert rules
 GitHub Actions CI/CD with Trivy
 Terraform on AWS EC2
 AI alert summaries with Gemini
 SRE command-center frontend (live alert feed)
 Kubernetes (kind) deployment with Helm and HPA
 Slack/Email notifications
 HTTPS with a reverse proxy
👤 Author
Vinayak Banakar: DevOps / Cloud Operations

GitHub: Vinayak-Banakar
LinkedIn: vinayak-banakar
Docker Hub: vinayak0910
⭐ If you found this useful, consider giving the repo a star.
