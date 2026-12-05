# DevOps Flask Portfolio

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Azure%20App%20Service-0078D4?style=flat-square&logo=microsoftazure)](https://devops-flask-portfolio-erfra6fkeqgabfhy.westus3-01.azurewebsites.net/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-Azure%20Pipelines-0078D7?style=flat-square&logo=azuredevops&logoColor=white)](https://dev.azure.com/)

A personal portfolio web application built with **Python (Flask)** and deployed to **Microsoft Azure App Service (Linux)** using an automated end-to-end **GitHub → Azure Repos → Azure Pipelines** CI/CD workflow.

🔗 **Live Site:** [https://devops-flask-portfolio-erfra6fkeqgabfhy.westus3-01.azurewebsites.net/](https://devops-flask-portfolio-erfra6fkeqgabfhy.westus3-01.azurewebsites.net/)

---

## 🏗️ CI/CD Pipeline & Cloud Architecture

```text
┌─────────────┐    GitHub Actions     ┌──────────────┐    YAML Pipeline    ┌───────────────────────┐
│   GitHub    │ ────────────────────► │ Azure Repos  │ ──────────────────► │   Azure App Service   │
│ (main push) │  (Mirror Repository)  │ (CI/CD Sync) │  (Build & Deploy)   │  (Linux + Gunicorn)   │
└─────────────┘                       └──────────────┘                     └───────────────────────┘
```

### How the Automated Workflow Works

1. **Source Control & Repository Mirroring (`GitHub` → `Azure Repos`)**
   * **GitHub** serves as the primary source of truth for application code and workflow definitions.
   * Every push to `main` triggers `.github/workflows/mirror-to-azure.yml`, which mirrors the latest commit history to **Azure Repos** using a scoped Personal Access Token stored in GitHub Encrypted Secrets.

2. **Continuous Integration (`Azure Pipelines — Build Stage`)**
   * Incoming commits in Azure Repos automatically trigger `azure-pipelines.yml` on a Microsoft-hosted Ubuntu runner (`ubuntu-latest`).
   * The pipeline creates an isolated Python virtual environment, installs dependencies from `requirements.txt`, and packages the application into a versioned `.zip` artifact.

3. **Continuous Deployment (`Azure Pipelines — Deploy Stage`)**
   * Upon a successful build, the `AzureWebApp@1` task authenticates via an Azure Resource Manager service connection and deploys the artifact to **Azure App Service (Linux)**.
   * Azure extracts the bundle into `/home/site/wwwroot` and runs the Flask application behind **Gunicorn** over enforced HTTPS.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & Server** | Python 3.12, Flask, Gunicorn |
| **Frontend** | HTML5, CSS3, JavaScript, Jinja2 Templates |
| **Source Control & Sync** | Git, GitHub, GitHub Actions, Azure Repos |
| **CI/CD Orchestration** | Azure Pipelines (Multi-stage YAML) |
| **Cloud Hosting** | Microsoft Azure App Service (Linux) |

---

## 🔐 Security & Configuration Management

* **Zero Hardcoded Secrets:** Production credentials (such as `SECRET_KEY`) are stored in **Azure App Service Environment Variables** and loaded dynamically via `os.environ`.
* **Local Environment Parity:** Local development uses `python-dotenv` with an untracked `.env` file excluded by `.gitignore`.
* **Enforced TLS/HTTPS:** All traffic is served over encrypted HTTPS using Azure's managed SSL certificate.

---

## 💻 Running Locally

Follow these steps to run the portfolio on your local machine:

1. **Clone the repository**
   ```bash
   git clone https://github.com/HanitaAbHamid/devops-flask-portfolio.git
   cd devops-flask-portfolio
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure local environment variables**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your-local-development-secret-key
   ```

5. **Start the Flask development server**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## 📂 Project Structure

```text
devops-flask-portfolio/
├── .github/
│   └── workflows/
│       └── mirror-to-azure.yml   # GitHub Actions workflow to mirror pushes to Azure Repos
├── static/                       # CSS stylesheets, images, and client-side assets
├── templates/                    # Jinja2 HTML templates
├── app.py                        # Main Flask application entry point
├── azure-pipelines.yml           # Azure DevOps multi-stage CI/CD pipeline
├── requirements.txt              # Python dependencies (Flask, gunicorn, etc.)
└── README.md                     # Project documentation
```