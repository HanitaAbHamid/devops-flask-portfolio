# Flask Portfolio — Docker & Azure DevOps CI/CD

A Python Flask + SQLAlchemy portfolio web application containerized with Docker + Gunicorn and deployed automatically to Azure App Service via Azure DevOps Pipelines.
**Live Portfolio:** [https://profile.hanita.sg/](https://profile.hanita.sg/)

---

## CI/CD Architecture

```mermaid
flowchart LR
    Dev["Developer<br/>(git push to main)"] --> GH["GitHub<br/>Source Control"]

    subgraph CI ["CI — Continuous Integration"]
        T["1. Run Tests<br/>pytest (Python 3.12)"] --> B["2. Build & Push<br/>Docker + Gunicorn"]
    end

    subgraph CD ["CD — Continuous Deployment"]
        ACR["3. Azure ACR<br/>myuniqueregistry2026"] -.->|Managed Identity<br/>AcrPull| WebApp["4. Azure Web App<br/>hanita (Port 8000)"]
    end

    GH -->|Triggers Pipeline| T
    B -->|acr-myuniqueregistry2026| ACR
    B -->|azure-arm-hanita| WebApp
```

### How It Works
- **Source Control (GitHub):** Every push to `main` triggers the Azure DevOps pipeline defined in `azure-pipelines.yml`.
- **CI — Continuous Integration:**
  1. **Run Tests:** Installs dependencies from `requirements.txt` and runs `pytest` on Python 3.12. If any test fails, the pipeline stops.
  2. **Build & Push:** Builds a Docker image running **Gunicorn** on port `8000` and pushes it to **Azure Container Registry (ACR)**.
- **CD — Continuous Deployment:**
  3. **Azure ACR:** Stores versioned container images (`$(Build.BuildId)` and `latest`).
  4. **Azure Web App:** Pulls the new image securely using **System-Assigned Managed Identity** (`AcrPull` role, no passwords) and serves it over HTTPS on `WEBSITES_PORT=8000`.

---

## 1. Local Installation (Python)

```bash
git clone https://github.com/HanitaAbHamid/devops-flask-portfolio.git
cd devops-flask-portfolio
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run tests:
```bash
pytest
```

Run the app locally:
```bash
python app.py
```

---

## 2. Run Locally with Docker

Build the image:
```bash
docker build -t flask-portfolio:local .
```

Run the container (mapped to port `8000`):
```bash
docker run -p 8000:8000 flask-portfolio:local
```

Open `http://localhost:8000` in your browser.

---

## 3. Deploy to Azure (One-Time Setup)

### A. Create Azure Resources
1. **Azure Container Registry (ACR):**
   - In the Azure Portal, search **Container registries** → **+ Create**.
   - Create a Resource Group (e.g., `portfolio_test_rg`) and a unique Registry name (e.g., `myuniqueregistry2026`).
2. **Azure Web App (Container):**
   - Search **Web App** → **+ Create** in the same Resource Group.
   - **Publish:** `Container` | **Operating System:** `Linux` | **Plan:** `Basic B1` (or higher).

### B. Connect Web App to ACR (Managed Identity & Port)
1. Open your Web App → **Settings → Identity** → set **Status** to **On** → **Save**.
2. Click **Azure role assignments** → **+ Add role assignment** → **Scope:** `Resource group` (`portfolio_test_rg`) → **Role:** `AcrPull` → **Save**.
3. Open **Azure Cloud Shell** (`>_`) and enable Managed Identity pull:
   ```bash
   az webapp config set --resource-group portfolio_test_rg --name hanita --generic-configurations '{"acrUseManagedIdentityCreds": true}'
   ```
4. Under **Settings → Environment variables**, add `WEBSITES_PORT` = `8000` → **Apply**.

---

## 4. Configure Azure DevOps CI/CD

1. **Create a Project** in `dev.azure.com` (e.g., `Portfolio_test`) and connect your GitHub repo under **Pipelines → Create Pipeline → GitHub → Existing Azure Pipelines YAML file** (`/azure-pipelines.yml`).
2. **Create Service Connections** (**Project settings → Pipelines → Service connections**):
   - **Azure Resource Manager** (Workload Identity federation automatic) for `portfolio_test_rg` → name it `azure-arm-hanita` (check *Grant access permission to all pipelines*).
   - **Docker Registry → Azure Container Registry** for `myuniqueregistry2026` → name it `acr-myuniqueregistry2026` (check *Grant access permission to all pipelines*).
3. **Create Environment:** Go to **Pipelines → Environments → Create environment** → name it `production` (Resource: `None`).
4. **Run the Pipeline:** Push to `main` or click **Run pipeline** in Azure DevOps.
