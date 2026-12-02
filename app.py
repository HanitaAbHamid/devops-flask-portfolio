import os
from datetime import datetime
from functools import wraps
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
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

OLD_DEFAULT_BIO_PREFIX = "Results-driven IT Operations & Support specialist"

INITIAL_PROFILE = {
    "name": "Hanita Binte Ab Hamid",
    "role": "Cloud Support & DevOps Student · Linux, Python & CI/CD",
    "location": "Singapore (Open to Hybrid / Remote Roles)",
    "availability": "Open to Cloud Support, Junior DevOps & Site Reliability Roles after February 2027",
    "bio": (
        "Hi, I'm Hanita! A Cloud Support and DevOps student in Singapore, training through the "
        "Generation programme at Temasek Polytechnic. I started from zero in Linux and worked my "
        "way through it step by step, building real projects along the way: a network scanner with "
        "a web dashboard, Python automation tools, and a full deployment with CI/CD. I enjoy "
        "solving problems, keeping systems running smoothly, and learning by doing. I'm looking "
        "for Cloud Support, Junior DevOps or Site Reliability roles after February 2027, and I'm "
        "open to hybrid or remote work."
    ),
    "linkedin": "https://www.linkedin.com/feed/foryou/",
    "github": "https://github.com/HanitaAbHamid",
    "youtube": "https://www.youtube.com/@hanita.datascience",
    "email": "hanita.sg@gmail.com",
}

INITIAL_PROJECTS = [
    {
        "tab_label": "Capstone Project",
        "title": "SkillPulse SG — Singapore Job-Matching Platform",
        "tag": "Group Capstone Project · Cloud & DevOps",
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
        "tab_label": "Assignment 1",
        "title": "Automated Linux Network Discovery Tool",
        "tag": "Assignment 1 · Linux Administration & Scripting",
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
        "tab_label": "Assignment 2",
        "title": "Python Sliding-Window & Telemetry CLI Analyzer",
        "tag": "Assignment 2 · Python Strings, Exceptions & Linux CLI",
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
]

CORE_SKILLS = [
    {
        "id": "cloud-iac",
        "category": "Cloud & IaC",
        "title": "Cloud & Infrastructure as Code",
        "summary": "Provisioning cloud resources and packaging applications for reliable, repeatable deployments.",
        "accent": "teal",
        "icon": "cloud",
        "focus": "Cloud & Containers",
        "tags": ["Microsoft Azure", "Terraform", "Docker", "Azure Container Registry"],
        "highlights": [
            "Containerize full-stack web applications with Docker for consistent builds across environments.",
            "Manage container images in Azure Container Registry and provision infrastructure with Terraform.",
            "Deploy and troubleshoot cloud-hosted services on Microsoft Azure.",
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
        "tags": ["GitHub Actions", "Git & GitHub", "Automated Testing", "Deployment Pipelines"],
        "highlights": [
            "Build automated build, test, and deployment workflows using GitHub Actions.",
            "Maintain clean Git branching, commit history, and pull request workflows.",
            "Verify application behavior with automated pytest suites before shipping.",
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
            "Started from zero in Linux and built real Ubuntu administration workflows step by step.",
            "Write Bash automation scripts scheduled via cron and hardened with UFW firewall rules.",
            "Develop Python CLI utilities and database-backed Flask web applications.",
        ],
    },
    {
        "id": "reliability-ops",
        "category": "Operations",
        "title": "Service Reliability & Operations",
        "summary": "Bringing structured incident discipline, operational clarity, and user-first design to every build.",
        "accent": "peach",
        "icon": "shield",
        "focus": "SRE & Support",
        "tags": ["ITIL Service Operations", "SQLite & Flask-SQLAlchemy", "Troubleshooting", "UI/UX (Figma)"],
        "highlights": [
            "Apply calm, methodical troubleshooting to keep Linux and cloud systems running smoothly.",
            "Design clean relational schemas with SQLite and Flask-SQLAlchemy.",
            "Combine operational reliability with clear, responsive interfaces.",
        ],
    },
]

PROJECT_CARD_ACCENTS = ["mauve", "lavender", "sapphire", "pink", "teal", "green"]
PROJECT_CARD_ICONS = ["rocket", "network", "code", "layers", "server", "book"]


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


def is_admin():
    return bool(session.get("is_admin"))


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not is_admin():
            flash("Please log in as admin to add or edit assignments.", "error")
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped


def seed_database():
    profile_row = Profile.query.first()
    if profile_row is None:
        db.session.add(Profile(**INITIAL_PROFILE))
    elif profile_row.bio.startswith(OLD_DEFAULT_BIO_PREFIX):
        profile_row.name = INITIAL_PROFILE["name"]
        profile_row.role = INITIAL_PROFILE["role"]
        profile_row.availability = INITIAL_PROFILE["availability"]
        profile_row.bio = INITIAL_PROFILE["bio"]
    elif profile_row.name == "Hanita Binte Hamid":
        profile_row.name = INITIAL_PROFILE["name"]

    if AssignmentProject.query.first() is None:
        for proj in INITIAL_PROJECTS:
            db.session.add(AssignmentProject(**proj))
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
                "description": "Tech demos, learning walkthroughs, and project showcases.",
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
                "description": "Reach out directly about roles, collaborations, or project feedback.",
            }
        )
    return links


with app.app_context():
    db.create_all()
    seed_database()


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        sender_name = request.form.get("name", "").strip()
        sender_email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if sender_name and sender_email and message:
            new_comment = Comment(
                author_name=sender_name,
                author_email=sender_email,
                subject=subject,
                message=message,
            )
            db.session.add(new_comment)
            db.session.commit()
            flash(f"Thank you, {sender_name}! Your comment has been posted.", "success")
            return redirect(url_for("home") + "#comments")

        flash("Please fill in your name, email, and comment before submitting.", "error")

    profile_row = Profile.query.first()
    if profile_row is None:
        seed_database()
        profile_row = Profile.query.first()

    projects_list = AssignmentProject.query.order_by(AssignmentProject.id.asc()).all()
    comments_list = Comment.query.order_by(Comment.created_at.desc(), Comment.id.desc()).all()
    social_links = build_social_links(profile_row)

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
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if is_admin():
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        next_url = request.form.get("next") or url_for("home")

        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["is_admin"] = True
            flash("Logged in with admin rights. You can now add and edit assignments.", "success")
            return redirect(next_url)

        flash("Invalid admin username or password.", "error")

    return render_template("login.html", profile=Profile.query.first(), next_url=request.args.get("next", ""))


@app.route("/logout", methods=["POST"])
@admin_required
def logout():
    session.pop("is_admin", None)
    flash("You have logged out of admin mode.", "success")
    return redirect(url_for("home"))


@app.route("/projects/add", methods=["POST"])
@admin_required
def add_project():
    tab_label = request.form.get("tab_label", "").strip() or "Assignment"
    title = request.form.get("title", "").strip()
    tag = request.form.get("tag", "").strip() or tab_label
    description = request.form.get("description", "").strip()
    tech_stack = request.form.get("tech_stack", "").strip()
    highlights = request.form.get("highlights", "").strip()
    repo_url = request.form.get("repo_url", "").strip()

    if not title or not description:
        flash("Assignment title and description are required.", "error")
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
    app.run(debug=True, port=8000)
