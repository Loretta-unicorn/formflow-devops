# FormFlow — Phase 0 Architecture & Design Decisions

## 1. System Topology (Single-Host 3-Tier Compose)
- **Decision:** Run `frontend` (Nginx), `backend` (Flask), and `db` (PostgreSQL 16) as isolated services on a shared Docker Compose network, exposing only port `80` on the host.
- **Why:** Keeps local and VM deployments identical with minimal operational overhead while preventing direct external access to the database or internal API port.

## 2. Reverse Proxy & API Routing (Nginx)
- **Decision:** Route `/` to static frontend assets and `/api/*` internally to `http://backend:5000/api/*` via Nginx.
- **Why:** Eliminates browser CORS friction, keeps backend port exposure private to the container network, and gives a single entry point for headers, routing, and future TLS termination.

## 3. Data Persistence & Startup Resilience (PostgreSQL + Named Volume)
- **Decision:** Back PostgreSQL with a named Docker volume (`pgdata`) and gate `backend` startup on a `pg_isready` healthcheck with connection retries.
- **Why:** Container filesystems are ephemeral—a named volume preserves data across container recreation—while healthchecks and startup retries prevent race conditions when the database takes a moment to initialize.

## 4. Immutable Traceability & Fast Rollbacks (`v1.0-<short-sha>`)
- **Decision:** Tag built images using `v1.0-<short-sha>` (version + Git commit short SHA) and drive deployments from `.env` (`IMAGE_TAG`) rather than relying on mutable `latest` alone.
- **Why:** Every running container maps directly to a specific Git commit for auditability and debugging. Rolling back a bad release is deterministic: set `IMAGE_TAG` to the previous known-good tag and run `docker compose pull && docker compose up -d`.

## 5. Secrets & Configuration Hygiene
- **Decision:** Keep `.env` out of version control via `.gitignore`, document expected variables in `.env.example`, and inject CI/CD and server credentials via GitHub Actions Secrets / environment variables.
- **Why:** Separates code from environment-specific configuration and prevents accidental credential leaks in Git history.
