# Phase 0 — Architecture Design, Versioning & Secrets Plan

This document records the core architectural decisions, tier boundaries, release tagging strategy, and secrets management controls established for deploying FormFlow on Microsoft Azure.

---

## 1. Tier Boundaries & Isolation

FormFlow is separated into three containerized tiers orchestrated via Docker Compose on an Ubuntu 24.04 Azure VM (`Standard_F1as_v7`). Isolating each tier ensures that static assets, application logic, and database state can be maintained or rolled back independently.

| Tier | Service / Runtime | Network Exposure | Persistent State | Architectural Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend** | NGINX | Public port `80` (`HTTP`) | None (stateless) | Serves static assets and reverse-proxies `/api` requests to the backend, keeping internal containers hidden from direct public exposure. |
| **Backend** | Flask | Internal Docker bridge network only | None (stateless) | Encapsulates application logic and database queries; can be restarted or swapped during version rollbacks without touching stored records. |
| **Database** | PostgreSQL | Internal port `5432` only (never published publicly) | Named Docker volume (`pgdata`) | Holds all persistent state; isolated on the internal bridge network and backed by a named volume so records survive container recreation. |

![Docker Compose Configuration](screenshots/03-docker-compose-and-env.png)

---

## 2. Versioning & Release Tagging Strategy

* **Explicit Version Tags (`${IMAGE_TAG}`):** `docker-compose.yml` uses `${IMAGE_TAG}` (for example, `v0.1.0`) rather than unpinned `latest` tags so deployments remain traceable and reproducible.
* **Controlled Rollbacks via `workflow_dispatch`:** `.github/workflows/deploy.yml` supports manual workflow runs with an `image_tag` input to redeploy a prior release tag without rebuilding source code.

---

## 3. Secrets & Configuration Management Plan

No secrets, private keys, or credentials are hardcoded in `docker-compose.yml`, application files, or Git history.

| Secret / Variable | Storage Location | Protection | Purpose |
| :--- | :--- | :--- | :--- |
| `SSH_HOST` | GitHub Repository Secrets | Encrypted in GitHub Actions | Target Azure VM Public IPv4 address for SSH deployment. |
| `SSH_USER` | GitHub Repository Secrets | Encrypted in GitHub Actions | Linux user (`lorettaefemini`) on the Azure VM. |
| `SSH_PRIVATE_KEY` | GitHub Repository Secrets | Encrypted in GitHub Actions (Ed25519 key) | Authenticates `appleboy/ssh-action` over SSH. |
| `POSTGRES_DB` | VM Host (`~/formflow-devops/.env`) | `chmod 600` | PostgreSQL database name injected via `${POSTGRES_DB}`. |
| `POSTGRES_USER` | VM Host (`~/formflow-devops/.env`) | `chmod 600` | Database username injected via `${POSTGRES_USER}`. |
| `POSTGRES_PASSWORD` | VM Host (`~/formflow-devops/.env`) | `chmod 600` | Database password injected via `${POSTGRES_PASSWORD}`. |
| `SECRET_KEY` | VM Host (`~/formflow-devops/.env`) | `chmod 600` | Application secret key injected via `${SECRET_KEY}`. |
| `IMAGE_TAG` | VM Host (`~/formflow-devops/.env`) | `chmod 600` | Active release image tag (e.g., `v0.1.0`). |

![GitHub Repository Secrets](screenshots/02-github-secrets.png)
