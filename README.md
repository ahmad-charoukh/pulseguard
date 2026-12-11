# PulseGuard | ESOF401

[![CI/CD](https://github.com/ahmad-charoukh/pulseguard/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmad-charoukh/pulseguard/actions/workflows/ci.yml)

A small service-observability lab built with FastAPI. It checks three **fixed local** targets (healthy, missing route, unavailable port) and records actual response times, HTTP outcomes, structured logs and Prometheus metrics. No external URLs, accounts or persistent service registry are accepted. The last six check times are held in the browser tab only.


## Project Team

| Team member | Responsibilities |
| --- | --- |
| [Ahmad Charoukh](https://github.com/ahmad-charoukh) | Application development, Docker, CI/CD and repository maintenance |
| [HİBE ALSALIH](https://github.com/Hiba-a12) | Functional testing, monitoring verification and log analysis |

Both team members are responsible for understanding and demonstrating the system.

## Project status

PulseGuard is a small service monitoring and observability application developed for ESOF401.

Verified results:
- Five Docker containers running.
- Ten automated tests passed locally.
- GitHub Actions pipeline completed successfully.
- Prometheus target connected.
- Four Grafana monitoring panels.
- Loki structured JSON logging and error filtering.
- Prometheus alerting rules configured and tested.
- Responsive desktop and mobile interface.

The deployment is a local lab with temporary automated CI deployment, not a public production hosting service.

AI assistance was used during development. Configuration examples must be reviewed and understood according to the course requirements.

## Quick start (Windows PowerShell, Docker Desktop running)

Clone the repository and open it in your terminal.

    git clone https://github.com/ahmad-charoukh/pulseguard.git
    cd pulseguard

```powershell
Copy-Item .env.example .env
notepad .env
```

Set `PULSEGUARD_OWNER` to your name or student ID if you want it visible in the UI and logs. Set a unique local Grafana admin password if needed. Never commit `.env`. For public evidence, avoid publishing your student ID unless you intend to disclose it.

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

- Application: http://localhost:8000
- Health API: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics
- Prometheus targets: http://localhost:9090/targets (look for UP)
- Grafana dashboard: http://localhost:3000/d/pulseguard (local anonymous viewer enabled; administrator login uses your own `.env` password)

Click **Run health checks** several times. One success and two intentional failures are expected. To produce sustained metrics, use `py -3 scripts/traffic.py` or repeat checks manually, then allow at least two scrapes. In Grafana select the last 15 minutes. For the bonus, log in as admin (or a user with Explore access), choose Explore > Loki, and run:

```logql
{job="pulseguard"}
{job="pulseguard"} | json | level="ERROR"
```

Loki is a local lab service with no public port; Alloy reads the JSON file in a shared volume. If a component fails, inspect `docker compose logs app prometheus grafana loki alloy`. The examples use named volumes for application logs, Prometheus, Grafana and Alloy; Loki storage is local/ephemeral. To stop the lab: `docker compose down` (keeps named volumes). For a deliberate full reset only: `docker compose down -v` (deletes stored data).

## Run only the application without Docker

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
$env:PULSEGUARD_OWNER = 'YOUR NAME'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

If Python 3.12 is not installed, install it first. This method only starts the web app and does not start the monitoring stack. Use a separate terminal for `scripts/traffic.py`.

## Endpoints

| Method / path | Role |
| --- | --- |
| GET / | Responsive dashboard |
| GET /health | JSON service health |
| GET /api/checks | Run checks on three local targets |
| GET /metrics | Prometheus metrics exposition |

The missing route is intentionally undefined. It returns 404, and port 1 should refuse connections. The probes run without following redirects and use short timeouts; the service names and metric labels are bounded. The web application is a local demo, not a production-grade external monitoring SaaS.

## Architecture

```mermaid
flowchart TD
  G[GitHub repository] --> CI[GitHub Actions: build / test / package]
  CI --> D[Temporary CI container / smoke test]
  G --> C[Local Docker Compose]
  C --> A[PulseGuard FastAPI]
  U[Browser] --> A
  A --> T[Fixed local target probes]
  P[Prometheus] -->|scrape /metrics| A
  A -->|JSON file| F[Shared log volume]
  F --> B[Grafana Alloy]
  B --> L[Loki]
  P --> V[Grafana dashboard]
  L --> V
```

## CI/CD Pipeline

Create a public repository yourself after reviewing the code/configuration and checking for private information. Push only project files, not your report/cover/student data or private screenshots. `.github/workflows/ci.yml` installs dependencies, compiles Python, runs pytest, builds an image, runs a temporary container and verifies endpoints. The temporary CI deployment is not a permanent public production host. Open the Actions tab and capture your own successful run. A registry push is optional and is not implemented.

## Reference configuration walkthrough

- Dockerfile: `FROM` chooses the Python base; `WORKDIR` sets directory; `COPY` transfers app files; `RUN` installs dependencies and creates a non-root user; `USER` drops root; `HEALTHCHECK` probes the app; `CMD` launches Uvicorn.
- Compose: `services` defines the stack; port mappings bind to localhost only; volumes share logs and persist relevant state; service names provide internal DNS; `depends_on` is start ordering, not readiness.
- Actions: `on` sets triggers; `permissions` grants read access only; steps perform build, test, package, temporary deploy, then cleanup.
- Prometheus: `scrape_interval: 5s` sets collection frequency, `metrics_path` sets the endpoint and `app:8000` identifies the container. The dashboard uses rate, histogram quantiles and outcome counters.
- Grafana: provisioning YAML links internal data sources and loads the dashboard JSON. Four panels cover request rate, p95 latency, check results and error rate.
- Loki/Alloy: file discovery identifies the shared JSON log; the source reads it; the write component pushes it to Loki. Grafana queries with LogQL and parses JSON to filter level.

## Official learning references

- https://docs.docker.com/get-started/
- https://docs.github.com/en/actions/tutorials/build-and-test-code/python
- https://prometheus.io/docs/prometheus/latest/getting_started/
- https://grafana.com/docs/grafana/latest/administration/provisioning/
- https://grafana.com/docs/loki/latest/setup/install/docker/
- https://grafana.com/docs/alloy/latest/tutorials/logs-and-relabeling-basics/
- https://fastapi.tiangolo.com/tutorial/

See `docs/START_HERE_AR.md` and `docs/REPORT_GUIDE.md` for the remaining student work.


## Project Features

- Improved responsive dashboard.
- Optional browser-based automatic checks every 30 seconds.
- Prometheus alert rules.
- Additional security regression tests.
- Updated GitHub Actions.
- Monitoring tools restricted to the host computer.

## Alerting

Open http://localhost:9090/alerts

PulseGuardDown detects application downtime.
ServiceUnavailable detects recent failed service checks.

Generate demonstration traffic:

    python scripts/traffic.py

The intentional unavailable service can trigger a warning alert.

## Security

- Fixed monitoring targets.
- HTML escaping.
- Non-root application container.
- Localhost-only published ports.
- Environment-based credentials.
- Private .env file excluded from Git.

## Repository

https://github.com/ahmad-charoukh/pulseguard
