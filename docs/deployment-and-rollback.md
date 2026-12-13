# Deployment & Rollback Runbook

This runbook covers host preparation on the Azure VM, automated CI/CD deployment via GitHub Actions, post-deploy verification, and rollback steps.

---

## 1. Host Prerequisites (`~/formflow-devops` on Azure VM)

On the Azure VM (`Standard_F1as_v7`, Ubuntu 24.04, user `lorettaefemini`):

1. **Verify `~/formflow-devops` contains `docker-compose.yml` and `.env`:**
   ```bash
   ls -la ~/formflow-devops
