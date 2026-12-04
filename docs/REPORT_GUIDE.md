# ESOF401 report — student completion guide (10–15 pages excluding cover/appendices)

Use the instructor's original Word cover and add your name, student ID and department. Save as `Name_Surname_StudentID_ESOF401_Final.docx`. The outline below is not a finished report; replace prompts with your own explanations and observed results. No invented screenshots or success claims.

| Section | Suggested pages | What to write |
| --- | ---: | --- |
| Introduction and scope | 1 | Objective, why small local app, endpoint table |
| Architecture | 1 | Draw your architecture showing CI, container, metrics, logs and UI |
| Docker | 2 | Explain your Dockerfile and Compose lines, include real ps and health evidence |
| GitHub Actions | 2 | Explain triggers and each step; screenshot the successful run; state deployment is temporary CI |
| Monitoring | 2 | Explain /metrics, scrape interval, service DNS, PromQL and four panels; screenshot UP and dashboard |
| Optional Loki | 1 | Explain Alloy, shared file, Loki and LogQL; screenshot general search and ERROR filter |
| Tool justification | 1 | Compare Docker/Podman, Actions/Jenkins, Prometheus+Grafana/alternative monitoring, Loki/ELK |
| Reproducibility and tests | 1 | Clean run instructions, actual test results and observations |
| Problems, lessons and conclusion | 1 | Describe issues you personally encountered, fixes, limitations and learning |

## Evidence checklist
- App and health endpoint with name or student ID visible somewhere in evidence
- `docker compose ps` and successful health status
- GitHub Actions build/test/package/deploy success
- Prometheus target UP and metric data
- Grafana at least two populated panels after generated traffic
- Loki all logs and ERROR filter (if claiming bonus)
- Public GitHub link and working README

## AI disclosure (write accurately in your own words)
The initial application scaffold, visual styling, example configurations and documentation guidance were AI-assisted. Describe honestly what you personally rewrote, configured, ran and debugged. The assignment requires you to write the tool configurations yourself; do not submit examples unchanged as if they were your own work. Ask the instructor if uncertain about the permitted scope of assistance.
