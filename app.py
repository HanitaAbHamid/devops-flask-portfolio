import os
from datetime import datetime
from functools import wraps
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    render_template_string,
    request,
    session,
    url_for,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hanita_devops_portfolio_key")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "comments.db")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = generate_password_hash(
    os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")
)

db = SQLAlchemy(app)

OLD_DEFAULT_BIO_PREFIXES = (
    "Results-driven IT Operations & Support specialist",
    "Hi, I'm Hanita! A Cloud Support and DevOps student",
)

INITIAL_PROFILE = {
    "name": "Hanita Binte Ab Hamid",
    "role": "Cloud Support & Junior DevOps Engineer · Linux, Azure, Python & CI/CD",
    "location": "Singapore (Open to Remote & Hybrid Roles)",
    "availability": "Available for Junior DevOps, Cloud Support & Site Reliability Roles (Remote / Hybrid)",
    "bio": (
        "Hi, I'm Hanita — a Cloud Support and Junior DevOps Engineer based in Singapore with "
        "18+ years of ICT and operations experience. Most recently an IT & Operations Support "
        "Executive at London School of Business & Finance (LSBF), I bring hands-on expertise in "
        "Microsoft 365, Entra ID / SSO, Power Automate workflows, ITIL service operations, and "
        "operational reporting. I build and automate infrastructure using Ubuntu Linux, Python, "
        "Docker, Terraform, GitHub Actions, and Microsoft Azure — focused on keeping systems "
        "reliable, secure, and cost-efficient. Open to remote and hybrid opportunities."
    ),
    "linkedin": "https://www.linkedin.com/feed/foryou/",
    "github": "https://github.com/HanitaAbHamid",
    "youtube": "https://www.youtube.com/@hanita.datascience",
    "email": "hanita.sg@gmail.com",
}

INITIAL_PROJECTS = [
    {
        "tab_label": "Cloud & CI/CD",
        "title": "SkillPulse SG — Cloud-Native Job-Matching Platform",
        "tag": "Cloud Architecture & CI/CD",
        "description": (
            "Full-stack web application tailored for the Singapore employment ecosystem featuring "
            "multi-role authentication, role-based access control, and automated job-matching alerts. "
            "Architected for cloud deployment with containerized services and automated CI/CD pipelines."
        ),
        "tech_stack": "Docker, Microsoft Azure, Azure Container Registry, GitHub Actions, Terraform",
        "highlights": (
            "Designed multi-role authentication workflows and access boundaries for job seekers and employers.\n"
            "Containerized the full-stack application for reproducible deployment on Microsoft Azure.\n"
            "Configured automated build, test, and deployment pipelines using GitHub Actions."
        ),
        "repo_url": "https://hanitaabhamid.github.io/skillpulse-singpass/",
    },
    {
        "tab_label": "Linux & Security",
        "title": "Automated Linux Network Discovery & Telemetry",
        "tag": "Linux Administration & Security Automation",
        "description": (
            "Automated network scanning and security auditing utility built on Ubuntu Linux. "
            "Scheduled background jobs scan local subnets for active hosts and open ports, publishing "
            "structured telemetry to an Apache2-hosted dashboard protected by UFW."
        ),
        "tech_stack": "Ubuntu Linux, Bash Scripting, Nmap, Cron, Apache2, PHP, UFW",
        "highlights": (
            "Engineered network_scan.sh to automate Nmap host discovery and port enumeration.\n"
            "Configured recurring unattended execution using Linux cron scheduling.\n"
            "Built a live web dashboard (network.php) served via Apache2 with UFW firewall rules."
        ),
        "repo_url": "https://github.com/HanitaAbHamid/network_scan",
    },
    {
        "tab_label": "Python & CLI",
        "title": "Python Sliding-Window & CPU Burst Analyzer",
        "tag": "Python CLI & Telemetry Engineering",
        "description": (
            "Executable Linux command-line utility built in Python to compute maximum contiguous series "
            "products and sliding-window telemetry bursts. Implements strict defensive input validation, "
            "custom ValueError exception handling, and interactive console execution."
        ),
        "tech_stack": "Python 3, Linux CLI (chmod +x), Exception Handling, Sliding-Window Algorithms",
        "highlights": (
            "Implemented sliding-window algorithm to calculate peak adjacent digit products and CPU burst metrics.\n"
            "Enforced defensive programming using ValueError checks for non-numeric strings and out-of-bounds window lengths.\n"
            "Configured Linux shebang (#!/usr/bin/env python3) and executable permissions (chmod +x) for direct shell execution."
        ),
        "repo_url": "https://github.com/HanitaAbHamid/devops-cpu-burst-monitor-hanita",
    },
    {
        "tab_label": "FinOps & Azure",
        "title": "Cloud Environment Cost Optimizer",
        "tag": "Azure FinOps & After-Hours Governance",
        "description": (
            "Automated Python FinOps audit utility that scans cloud environments for idle Dev and Test "
            "compute instances running after hours, flagging underutilized servers and calculating "
            "daily and monthly SGD cost savings."
        ),
        "tech_stack": "Python 3, Flask, FinOps Governance, Docker, Azure App Service",
        "highlights": (
            "Audits cloud server inventories to detect active Dev/Test instances running outside business hours.\n"
            "Flags idle compute resources for automated shutdown and computes real-time SGD daily and monthly savings.\n"
            "Integrated live into this portfolio with a health endpoint and CI/CD deployment pipeline."
        ),
        "repo_url": "/cost-optimizer",
    },
    {
        "tab_label": "Incident & Ticketing",
        "title": "DevOps Incident & Ticket Triage Console",
        "tag": "ITIL Operations, SLA Tracking & Automation",
        "description": (
            "Live operational ticketing and incident triage dashboard simulating daily DevOps and "
            "Cloud Support workflows — categorizing P1/P2/P3 alerts, tracking SLA compliance, and "
            "mapping incidents to automated runbooks."
        ),
        "tech_stack": "Python 3, Flask, ITIL Service Operations, SLA Monitoring, Runbook Automation",
        "highlights": (
            "Triages daily infrastructure, CI/CD, and identity/access tickets by severity and SLA window.\n"
            "Maps recurring incidents (disk usage, pipeline failures, Entra ID/SSO lockouts) to standard runbooks.\n"
            "Built on real-world Level 1/2 IT operations and ITIL Foundation experience."
        ),
        "repo_url": "/ticket-triage",
    },
]

CORE_SKILLS = [
    {
        "id": "cloud-iac",
        "category": "Cloud & IaC",
        "title": "Cloud & Infrastructure as Code",
        "summary": "Provisioning cloud resources and packaging applications for reliable, repeatable deployments.",
        "accent": "teal",
        "icon": "cloud",
        "focus": "Azure & Containers",
        "tags": ["Microsoft Azure", "Terraform", "Docker", "Azure Container Registry"],
        "highlights": [
            "Containerize full-stack web applications with Docker for consistent builds across environments.",
            "Manage container images in Azure Container Registry and provision infrastructure with Terraform.",
            "Deploy, monitor, and optimize cloud-hosted services on Microsoft Azure.",
        ],
    },
    {
        "id": "cicd-git",
        "category": "CI/CD",
        "title": "CI/CD & Source Control",
        "summary": "Automating build, test, and release workflows with version control best practices.",
        "accent": "green",
        "icon": "pipeline",
        "focus": "Automation",
        "tags": ["GitHub Actions", "Git & GitHub", "Automated Testing", "Power Automate"],
        "highlights": [
            "Build automated build, test, and deployment workflows using GitHub Actions.",
            "Maintain clean Git branching, commit history, and pull request workflows.",
            "Automate operational and onboarding workflows using Power Automate and Python.",
        ],
    },
    {
        "id": "linux-python",
        "category": "Linux & Python",
        "title": "Linux Systems & Python Scripting",
        "summary": "Automating host diagnostics, scheduled jobs, firewall rules, and defensive CLI utilities.",
        "accent": "yellow",
        "icon": "terminal",
        "focus": "Systems & CLI",
        "tags": ["Ubuntu Linux", "Bash & Cron", "Python 3 & Flask", "Nmap & UFW"],
        "highlights": [
            "Administer Ubuntu Linux servers, cron schedules, Apache2 services, and UFW firewall rules.",
            "Write Bash and Python automation scripts for network discovery, telemetry, and FinOps audits.",
            "Develop database-backed Flask web applications with clean RESTful routes.",
        ],
    },
    {
        "id": "reliability-ops",
        "category": "Operations",
        "title": "Service Reliability, ITIL & Identity",
        "summary": "Bringing structured incident discipline, M365/Entra ID expertise, and operational clarity.",
        "accent": "peach",
        "icon": "shield",
        "focus": "SRE & Support",
        "tags": ["ITIL Foundation", "Entra ID & SSO", "Microsoft 365", "Power BI Reporting"],
        "highlights": [
            "Apply ITIL Foundation incident and service-request discipline to keep systems running smoothly.",
            "Support identity, access, and SSO workflows (Entra ID, Intune, Microsoft 365).",
            "Build operational dashboards and network utilization reports in Power BI.",
        ],
    },
]

PROJECT_CARD_ACCENTS = ["mauve", "lavender", "sapphire", "teal", "pink", "green"]
PROJECT_CARD_ICONS = ["rocket", "network", "code", "layers", "server", "book"]

CLOUD_SERVERS = [
    {"name": "production-db-01", "env": "Prod", "status": "running"},
    {"name": "development-web-app", "env": "Dev", "status": "running"},
    {"name": "testing-api-service", "env": "Test", "status": "running"},
    {"name": "staging-analytics", "env": "Staging", "status": "stopped"},
    {"name": "dev-sandbox-hanita", "env": "Dev", "status": "running"},
]

DEVOPS_TICKETS = [
    {
        "id": "INC-1042",
        "title": "Azure App Service high memory alert (88%)",
        "category": "Cloud / Azure",
        "priority": "P1 - Critical",
        "sla": "15m",
        "status": "In Progress",
        "runbook": "Inspect container metrics, scale out instance, capture heap/process snapshot",
    },
    {
        "id": "INC-1041",
        "title": "GitHub Actions CI build failing on Docker push",
        "category": "CI/CD",
        "priority": "P2 - High",
        "sla": "1h",
        "status": "Investigating",
        "runbook": "Verify ACR service principal token & GitHub Actions secrets",
    },
    {
        "id": "REQ-2089",
        "title": "Entra ID SSO & MFA reset for new remote engineer",
        "category": "Identity & Access",
        "priority": "P3 - Normal",
        "sla": "4h",
        "status": "Resolved",
        "runbook": "Verify identity, trigger SSPR / MFA re-registration, confirm M365 group access",
    },
    {
        "id": "INC-1039",
        "title": "Ubuntu Linux /var/log disk usage above 85%",
        "category": "Linux Ops",
        "priority": "P2 - High",
        "sla": "1h",
        "status": "Resolved",
        "runbook": "Run logrotate check, archive old logs, verify cron cleanup job",
    },
    {
        "id": "REQ-2085",
        "title": "After-hours Dev/Test VM auto-shutdown policy",
        "category": "FinOps",
        "priority": "P3 - Normal",
        "sla": "1d",
        "status": "Automated",
        "runbook": "Scheduled Python FinOps audit flags idle Dev/Test instances at 19:00 SGT",
    },
]

COST_OPTIMIZER_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Cloud Cost Optimizer — Hanita Ab Hamid</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px 16px; margin: 0; }
        .container { max-width: 760px; margin: auto; background: #1e293b; padding: 28px; border-radius: 12px; border: 1px solid #334155; }
        .topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
        .back-link { color: #38bdf8; text-decoration: none; font-size: 0.95rem; }
        .badge { background: rgba(52, 211, 153, 0.15); color: #34d399; padding: 4px 12px; border-radius: 999px; font-size: 0.8rem; font-weight: 600; }
        h2 { margin: 0 0 8px 0; }
        .subtitle { color: #94a3b8; font-size: 0.95rem; margin-bottom: 20px; }
        table { width: 100%; border-collapse: collapse; margin-top: 16px; }
        th, td { padding: 12px 10px; border-bottom: 1px solid #334155; text-align: left; }
        th { color: #94a3b8; font-size: 0.82rem; text-transform: uppercase; }
        .alert { color: #f87171; font-weight: bold; }
        .safe { color: #34d399; }
        .summary { margin-top: 24px; padding: 18px; background: #0f172a; border-radius: 8px; border: 1px solid #334155; }
        .summary p { margin: 6px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="topbar">
            <a href="/" class="back-link">← Back to Portfolio</a>
            <span class="badge">Python FinOps Audit Engine</span>
        </div>
        <h2>Cloud Environment Cost Audit</h2>
        <p class="subtitle">Automated after-hours governance scan detecting running Dev/Test compute instances to eliminate idle cloud spend.</p>
        <table>
            <tr><th>Server Name</th><th>Env</th><th>Status</th><th>Audit Action</th></tr>
            {% for s in audit.results %}
            <tr>
                <td><strong>{{ s.name }}</strong></td>
                <td>{{ s.env }}</td>
                <td>{{ s.status }}</td>
                <td class="{{ 'alert' if s.flagged else 'safe' }}">{{ s.action }}</td>
            </tr>
            {% endfor %}
        </table>
        <div class="summary">
            <p><strong>Total servers flagged for stopping:</strong> {{ audit.servers_to_stop }}</p>
            <p><strong>Estimated daily cost savings:</strong> ${{ audit.daily_savings_sgd }} SGD / day</p>
            <p><strong>Projected monthly savings (30 days):</strong> ${{ audit.monthly_savings_sgd }} SGD / month</p>
        </div>
    </div>
</body>
</html>
"""

TICKET_TRIAGE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>DevOps Incident & Ticket Triage — Hanita Ab Hamid</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px 16px; margin: 0; }
        .container { max-width: 920px; margin: auto; background: #1e293b; padding: 28px; border-radius: 12px; border: 1px solid #334155; }
        .topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
        .back-link { color: #38bdf8; text-decoration: none; font-size: 0.95rem; }
        .badge { background: rgba(56, 189, 248, 0.15); color: #38bdf8; padding: 4px 12px; border-radius: 999px; font-size: 0.8rem; font-weight: 600; }
        h2 { margin: 0 0 8px 0; }
        .subtitle { color: #94a3b8; font-size: 0.95rem; margin-bottom: 20px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 20px; }
        .metric { background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 14px; }
        .metric-label { color: #94a3b8; font-size: 0.78rem; text-transform: uppercase; }
        .metric-val { font-size: 1.35rem; font-weight: 700; margin-top: 4px; color: #f8fafc; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { padding: 12px 10px; border-bottom: 1px solid #334155; text-align: left; vertical-align: top; font-size: 0.92rem; }
        th { color: #94a3b8; font-size: 0.78rem; text-transform: uppercase; }
        .p1 { color: #f87171; font-weight: 700; }
        .p2 { color: #fbbf24; font-weight: 600; }
        .p3 { color: #34d399; font-weight: 600; }
        .runbook { color: #cbd5e1; font-size: 0.86rem; }
    </style>
</head>
<body>
    <div class="container">
        <div class="topbar">
            <a href="/" class="back-link">← Back to Portfolio</a>
            <span class="badge">ITIL & DevOps Daily Operations</span>
        </div>
        <h2>DevOps Incident & Ticket Triage Console</h2>
        <p class="subtitle">Daily Cloud Support & DevOps operational queue tracking SLA targets, severity, and automated runbook actions.</p>
        <div class="metrics">
            <div class="metric"><div class="metric-label">Active Queue</div><div class="metric-val">{{ tickets|length }} Tickets</div></div>
            <div class="metric"><div class="metric-label">SLA Compliance</div><div class="metric-val">100%</div></div>
            <div class="metric"><div class="metric-label">P1 Critical</div><div class="metric-val">{{ p1_count }}</div></div>
            <div class="metric"><div class="metric-label">Resolved / Auto</div><div class="metric-val">{{ resolved_count }}</div></div>
        </div>
        <table>
            <tr><th>ID</th><th>Issue</th><th>Category</th><th>Priority (SLA)</th><th>Status</th><th>Runbook Action</th></tr>
            {% for t in tickets %}
            <tr>
                <td><strong>{{ t.id }}</strong></td>
                <td>{{ t.title }}</td>
                <td>{{ t.category }}</td>
                <td class="{{ 'p1' if 'P1' in t.priority else ('p2' if 'P2' in t.priority else 'p3') }}">{{ t.priority }} ({{ t.sla }})</td>
                <td>{{ t.status }}</td>
                <td class="runbook">{{ t.runbook }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
"""


def run_cost_audit():
    results = []
    servers_to_stop = 0
    for server in CLOUD_SERVERS:
        if server["env"] in ("Dev", "Test") and server["status"] == "running":
            servers_to_stop += 1
            results.append(
                {
                    **server,
                    "action": "ALERT - Flagged to STOP (after hours)",
                    "flagged": True,
                }
            )
        else:
            results.append(
                {
                    **server,
                    "action": "SAFE - No modifications needed",
                    "flagged": False,
                }
            )
    return {
        "results": results,
        "servers_to_stop": servers_to_stop,
        "daily_savings_sgd": servers_to_stop * 10,
        "monthly_savings_sgd": servers_to_stop * 10 * 30,
    }


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    availability = db.Column(db.String(200), nullable=False)
    bio = db.Column(db.Text, nullable=False)
    linkedin = db.Column(db.String(255), nullable=False)
    github = db.Column(db.String(255), nullable=False)
    youtube = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(150), nullable=False)


class AssignmentProject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tab_label = db.Column(db.String(80), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    tag = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text, nullable=False)
    tech_stack = db.Column(db.String(300), nullable=False, default="")
    highlights = db.Column(db.Text, nullable=False, default="")
    repo_url = db.Column(db.String(255), nullable=False, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author_name = db.Column(db.String(100), nullable=False)
    author_email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(160), nullable=False, default="")
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    display_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def is_admin():
    return bool(session.get("is_admin"))


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    user = db.session.get(User, user_id)
    if user is None:
        session.pop("user_id", None)
    return user


def is_logged_in():
    return is_admin() or (get_current_user() is not None)


def safe_next_url(target, fallback=None):
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return fallback or url_for("home")


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            flash(
                "Oops! I'd love to know who's stopping by — please log in to leave a comment.",
                "error",
            )
            return redirect(url_for("login", next=url_for("home") + "#comments"))
        return view_func(*args, **kwargs)

    return wrapped


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not is_admin():
            flash("Please log in as admin to add or edit portfolio items.", "error")
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped


def seed_database():
    profile_row = Profile.query.first()
    if profile_row is None:
        db.session.add(Profile(**INITIAL_PROFILE))
    elif any(profile_row.bio.startswith(prefix) for prefix in OLD_DEFAULT_BIO_PREFIXES):
        profile_row.name = INITIAL_PROFILE["name"]
        profile_row.role = INITIAL_PROFILE["role"]
        profile_row.location = INITIAL_PROFILE["location"]
        profile_row.availability = INITIAL_PROFILE["availability"]
        profile_row.bio = INITIAL_PROFILE["bio"]
    elif profile_row.name == "Hanita Binte Hamid":
        profile_row.name = INITIAL_PROFILE["name"]

    if AssignmentProject.query.first() is None:
        for proj in INITIAL_PROJECTS:
            db.session.add(AssignmentProject(**proj))
    else:
        for proj in INITIAL_PROJECTS:
            existing = AssignmentProject.query.filter_by(repo_url=proj["repo_url"]).first()
            if existing is None:
                db.session.add(AssignmentProject(**proj))
            elif existing.tab_label in ("Capstone Project", "Assignment 1", "Assignment 2"):
                existing.tab_label = proj["tab_label"]
                existing.tag = proj["tag"]

    db.session.commit()


def build_social_links(profile_row):
    links = []
    if profile_row and profile_row.github:
        links.append(
            {
                "id": "github",
                "category": "Code",
                "title": "GitHub",
                "url": profile_row.github,
                "external": True,
                "accent": "lavender",
                "icon": "github",
                "status": "Active",
                "stat_label": "HANDLE",
                "stat_value": "@HanitaAbHamid",
                "description": "Source code, Linux scripts, Python CLI tools, and CI/CD workflows.",
            }
        )
    if profile_row and profile_row.linkedin:
        links.append(
            {
                "id": "linkedin",
                "category": "Social",
                "title": "LinkedIn",
                "url": profile_row.linkedin,
                "external": True,
                "accent": "blue",
                "icon": "linkedin",
                "status": "Open",
                "stat_label": "PROFILE",
                "stat_value": "Connect",
                "description": "Professional profile for Cloud Support, Junior DevOps, and SRE opportunities.",
            }
        )
    if profile_row and profile_row.youtube:
        links.append(
            {
                "id": "youtube",
                "category": "Video",
                "title": "YouTube",
                "url": profile_row.youtube,
                "external": True,
                "accent": "pink",
                "icon": "youtube",
                "status": "Channel",
                "stat_label": "CHANNEL",
                "stat_value": "@hanita.datascience",
                "description": "Tech demos, learning walkthroughs, and engineering showcases.",
            }
        )
    if profile_row and profile_row.email:
        links.append(
            {
                "id": "email",
                "category": "Contact",
                "title": "Email",
                "url": f"mailto:{profile_row.email}",
                "external": False,
                "accent": "rosewater",
                "icon": "mail",
                "status": "Direct",
                "stat_label": "INBOX",
                "stat_value": profile_row.email,
                "description": "Reach out directly about roles, collaborations, or feedback.",
            }
        )
    return links


with app.app_context():
    db.create_all()
    seed_database()


def _create_comment_for_session():
    profile_row = Profile.query.first()
    current_user = get_current_user()

    if is_admin():
        sender_name = profile_row.name if profile_row else "Admin"
        sender_email = profile_row.email if profile_row else "admin@portfolio.local"
    elif current_user is not None:
        sender_name = current_user.display_name
        sender_email = current_user.email
    else:
        flash(
            "Oops! I'd love to know who's stopping by — please log in to leave a comment.",
            "error",
        )
        return redirect(url_for("login", next=url_for("home") + "#comments"))

    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    if not message:
        flash("Please write a comment message before submitting.", "error")
        return redirect(url_for("home") + "#comments")

    new_comment = Comment(
        author_name=sender_name,
        author_email=sender_email,
        subject=subject,
        message=message,
    )
    db.session.add(new_comment)
    db.session.commit()
    flash(f"Thank you, {sender_name}! Your comment really made my day.", "success")
    return redirect(url_for("home") + "#comments")


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        if not is_logged_in():
            flash(
                "Oops! I'd love to know who's stopping by — please log in to leave a comment.",
                "error",
            )
            return redirect(url_for("login", next=url_for("home") + "#comments"))
        return _create_comment_for_session()

    profile_row = Profile.query.first()
    if profile_row is None:
        seed_database()
        profile_row = Profile.query.first()

    projects_list = AssignmentProject.query.order_by(AssignmentProject.id.asc()).all()
    comments_list = Comment.query.order_by(Comment.created_at.desc(), Comment.id.desc()).all()
    social_links = build_social_links(profile_row)
    current_user = get_current_user()
    logged_in = is_admin() or (current_user is not None)
    if is_admin():
        current_display_name = profile_row.name if profile_row else "Admin"
    elif current_user is not None:
        current_display_name = current_user.display_name
    else:
        current_display_name = ""

    return render_template(
        "index.html",
        profile=profile_row,
        projects=projects_list,
        skills=CORE_SKILLS,
        social_links=social_links,
        comments=comments_list,
        project_accents=PROJECT_CARD_ACCENTS,
        project_icons=PROJECT_CARD_ICONS,
        is_admin=is_admin(),
        is_logged_in=logged_in,
        current_user=current_user,
        current_display_name=current_display_name,
    )


@app.route("/cost-optimizer")
def cost_optimizer():
    return render_template_string(COST_OPTIMIZER_HTML, audit=run_cost_audit())


@app.route("/ticket-triage")
def ticket_triage():
    p1_count = sum(1 for t in DEVOPS_TICKETS if "P1" in t["priority"])
    resolved_count = sum(
        1 for t in DEVOPS_TICKETS if t["status"] in ("Resolved", "Automated")
    )
    return render_template_string(
        TICKET_TRIAGE_HTML,
        tickets=DEVOPS_TICKETS,
        p1_count=p1_count,
        resolved_count=resolved_count,
    )


@app.route("/comments/add", methods=["POST"])
@login_required
def add_comment():
    return _create_comment_for_session()


@app.route("/login", methods=["GET", "POST"])
def login():
    if is_logged_in():
        return redirect(safe_next_url(request.args.get("next")))

    if request.method == "POST":
        identifier = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        next_url = safe_next_url(request.form.get("next"))

        if identifier == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session.pop("user_id", None)
            session["is_admin"] = True
            flash("Logged in as Admin. You can manage portfolio items and post comments.", "success")
            return redirect(next_url)

        user = User.query.filter(
            (db.func.lower(User.username) == identifier.lower())
            | (db.func.lower(User.email) == identifier.lower())
        ).first()
        if user and check_password_hash(user.password_hash, password):
            session.pop("is_admin", None)
            session["user_id"] = user.id
            flash(f"Welcome back, {user.display_name}! You can now leave a comment.", "success")
            return redirect(next_url)

        flash("Invalid username/email or password.", "error")

    return render_template(
        "login.html",
        profile=Profile.query.first(),
        next_url=request.args.get("next", ""),
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if is_logged_in():
        return redirect(safe_next_url(request.args.get("next")))

    if request.method == "POST":
        display_name = request.form.get("display_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        next_url = safe_next_url(
            request.form.get("next"), fallback=url_for("home") + "#comments"
        )

        if not display_name or not username or not email or not password:
            flash("Please fill in all fields to create your account.", "error")
        elif len(password) < 6:
            flash("Please choose a password of at least 6 characters.", "error")
        elif password != confirm_password:
            flash("Passwords do not match. Please try again.", "error")
        elif username.lower() == ADMIN_USERNAME.lower() or User.query.filter(
            db.func.lower(User.username) == username.lower()
        ).first():
            flash("That username is already taken. Please pick another.", "error")
        elif User.query.filter(db.func.lower(User.email) == email).first():
            flash("An account with that email already exists. Please log in instead.", "error")
        else:
            user = User(
                username=username,
                display_name=display_name,
                email=email,
                password_hash=generate_password_hash(password),
            )
            db.session.add(user)
            db.session.commit()
            session.pop("is_admin", None)
            session["user_id"] = user.id
            flash(
                f"Welcome, {user.display_name}! You're logged in and ready to leave a comment.",
                "success",
            )
            return redirect(next_url)

    return render_template(
        "register.html",
        profile=Profile.query.first(),
        next_url=request.args.get("next", url_for("home") + "#comments"),
    )


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.pop("is_admin", None)
    session.pop("user_id", None)
    flash("You have logged out.", "success")
    return redirect(url_for("home"))


@app.route("/projects/add", methods=["POST"])
@admin_required
def add_project():
    tab_label = request.form.get("tab_label", "").strip() or "Engineering"
    title = request.form.get("title", "").strip()
    tag = request.form.get("tag", "").strip() or tab_label
    description = request.form.get("description", "").strip()
    tech_stack = request.form.get("tech_stack", "").strip()
    highlights = request.form.get("highlights", "").strip()
    repo_url = request.form.get("repo_url", "").strip()

    if not title or not description:
        flash("Title and description are required.", "error")
        return redirect(url_for("home") + "#projects")

    project = AssignmentProject(
        tab_label=tab_label,
        title=title,
        tag=tag,
        description=description,
        tech_stack=tech_stack,
        highlights=highlights,
        repo_url=repo_url,
    )
    db.session.add(project)
    db.session.commit()
    flash(f"Added '{title}' to your portfolio.", "success")
    return redirect(url_for("home") + "#projects")


@app.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_project(project_id):
    project = AssignmentProject.query.get_or_404(project_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if not title or not description:
            flash("Title and description cannot be empty.", "error")
            return render_template("edit_project.html", project=project, profile=Profile.query.first())

        project.tab_label = request.form.get("tab_label", "").strip() or project.tab_label
        project.title = title
        project.tag = request.form.get("tag", "").strip() or project.tab_label
        project.description = description
        project.tech_stack = request.form.get("tech_stack", "").strip()
        project.highlights = request.form.get("highlights", "").strip()
        project.repo_url = request.form.get("repo_url", "").strip()
        db.session.commit()
        flash(f"Updated '{project.title}'.", "success")
        return redirect(url_for("home") + "#projects")

    return render_template("edit_project.html", project=project, profile=Profile.query.first())


@app.route("/projects/<int:project_id>/delete", methods=["POST"])
@admin_required
def delete_project(project_id):
    project = AssignmentProject.query.get_or_404(project_id)
    title = project.title
    db.session.delete(project)
    db.session.commit()
    flash(f"Removed '{title}'.", "success")
    return redirect(url_for("home") + "#projects")


@app.route("/profile/edit", methods=["POST"])
@admin_required
def edit_profile():
    profile_row = Profile.query.first()
    if profile_row:
        profile_row.name = request.form.get("name", profile_row.name).strip() or profile_row.name
        profile_row.role = request.form.get("role", profile_row.role).strip() or profile_row.role
        profile_row.location = request.form.get("location", profile_row.location).strip() or profile_row.location
        profile_row.availability = request.form.get("availability", profile_row.availability).strip() or profile_row.availability
        profile_row.bio = request.form.get("bio", profile_row.bio).strip() or profile_row.bio
        profile_row.linkedin = request.form.get("linkedin", profile_row.linkedin).strip() or profile_row.linkedin
        profile_row.github = request.form.get("github", profile_row.github).strip() or profile_row.github
        profile_row.youtube = request.form.get("youtube", profile_row.youtube).strip() or profile_row.youtube
        profile_row.email = request.form.get("email", profile_row.email).strip() or profile_row.email
        db.session.commit()
        flash("Profile details updated.", "success")
    return redirect(url_for("home"))


@app.route("/comments/<int:comment_id>/edit", methods=["POST"])
@admin_required
def edit_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    updated_message = request.form.get("message", "").strip()
    if updated_message:
        comment.message = updated_message
        db.session.commit()
        flash("Comment updated.", "success")
    return redirect(url_for("home") + "#comments")


@app.route("/comments/<int:comment_id>/delete", methods=["POST"])
@admin_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    flash("Comment deleted.", "success")
    return redirect(url_for("home") + "#comments")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
