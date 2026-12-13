#### C. `docs/incident-report.md`

```markdown
# Incident & Troubleshooting Report

This document records the real operational incidents encountered while deploying FormFlow to Azure, how each was investigated, and how each was resolved.

---

## Incident 1: GitHub Actions SSH Deployment Failed Due to Private IP in `SSH_HOST`

* **Symptom:** `Deploy FormFlow to Azure VM` failed in the `Deploy over SSH` step (`exit code 1`) because the runner could not reach the target host.
* **Investigation Trail:** Checked the failed GitHub Actions step logs and compared the host value in `SSH_HOST` against the `formflow-vm` network details in the Azure Portal.
* **Root Cause:** `SSH_HOST` contained the VM's internal Private IP rather than its Public IPv4 address, making it unreachable from GitHub-hosted runners outside the Azure VNet.
* **Fix:** Updated `SSH_HOST` in **GitHub Settings → Secrets and variables → Actions** to use the VM's Public IPv4 address and confirmed `SSH_USER` was set to `lorettaefemini`.

---

## Incident 2: `docker compose` Failed (`no configuration file provided: not found`)

* **Symptom:** After SSH connected to `formflow-vm`, `docker compose` exited with status `1` and reported `no configuration file provided: not found`.
* **Investigation Trail:** Inspected the `Deploy over SSH` output in GitHub Actions and checked `ls -la ~/formflow-devops` on the VM, finding `.env` present while `docker-compose.yml` was only in the local WSL workspace.
* **Root Cause:** `docker-compose.yml` had not yet been copied into `~/formflow-devops` on the Azure VM before running the deployment workflow.
* **Fix:** Replaced dummy PostgreSQL values in `docker-compose.yml` with `${POSTGRES_USER}`, `${POSTGRES_PASSWORD}`, `${POSTGRES_DB}`, and `${IMAGE_TAG}`, transferred the file via `scp -i ~/.ssh/formflow_deploy ~/formflow-devops/docker-compose.yml lorettaefemini@<VM_IP>:~/formflow-devops/docker-compose.yml`, and verified both files existed in `~/formflow-devops`.

![Incident Troubleshooting Evidence](screenshots/07-incident-troubleshooting.png)

---

## Incident 3: `.env` File Missing When Running `chmod 600` After `nano`

* **Symptom:** Running `chmod 600 ~/formflow-devops/.env` after opening `nano` failed with `No such file or directory`.
* **Investigation Trail:** Ran `ls -la ~/formflow-devops` and saw `.env` had not been written to disk.
* **Root Cause:** Changes in `nano` stay in memory until explicitly written (`Ctrl + O` → `Enter`) before exiting (`Ctrl + X`).
* **Fix:** Used `cat << 'EOF' > ~/formflow-devops/.env ... EOF` to write `.env` directly to disk, followed immediately by `chmod 600 ~/formflow-devops/.env`.

---

## Incident 4: `scp` Hang & Public IP Change After VM Stop/Restart

* **Symptom:** After stopping (deallocating) and restarting `formflow-vm`, a manual `scp` command from the local Ubuntu terminal hung without output, and SSH/CI connections failed to reach the old IP.
* **Investigation Trail:** Cancelled the stalled `scp`, re-ran with `-o ConnectTimeout=10`, and checked the `formflow-vm` Overview page in the Azure Portal to find a new Public IPv4 address.
* **Root Cause:** Deallocating and restarting an Azure VM without a static Public IP assignment can assign a new Public IPv4 address.
* **Fix:** Updated `SSH_HOST` in GitHub Secrets with the new Public IPv4 address and used `-
