import os
import tempfile

# Use an isolated temporary SQLite database before importing app so tests never touch comments.db
_test_db_fd, _test_db_path = tempfile.mkstemp(suffix=".db")
os.close(_test_db_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{_test_db_path}"

import pytest  # noqa: E402
from app import app, db, Comment, User, seed_database  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db():
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_database()
        yield
        db.session.remove()


@pytest.fixture
def client():
    return app.test_client()


def test_homepage_loads_logged_out_prompt(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Hanita Binte Ab Hamid" in response.data
    assert b"Hi, I&#39;m Hanita!" in response.data or b"Hi, I'm Hanita!" in response.data
    assert b"Temasek Polytechnic" in response.data
    assert b"February 2027" in response.data
    assert b"profile.jpg" in response.data
    assert b"Visitor Notes &amp; Comments" in response.data
    assert b"Please log in to leave a comment" in response.data


def test_guest_cannot_post_comment_via_crafted_request(client):
    resp_root = client.post(
        "/",
        data={
            "name": "Attacker",
            "email": "attacker@example.com",
            "subject": "Bypass Attempt",
            "message": "Crafted POST request!",
        },
    )
    assert resp_root.status_code == 302
    assert "/login" in resp_root.location

    resp_add = client.post(
        "/comments/add",
        data={
            "subject": "Direct Endpoint",
            "message": "Crafted POST to /comments/add!",
        },
    )
    assert resp_add.status_code == 302
    assert "/login" in resp_add.location

    with app.app_context():
        assert Comment.query.count() == 0


def test_user_can_register_and_post_comment(client):
    reg_resp = client.post(
        "/register",
        data={
            "display_name": "Alex Tan",
            "username": "alextan",
            "email": "alex@example.com",
            "password": "securepassword",
            "confirm_password": "securepassword",
        },
        follow_redirects=True,
    )
    assert reg_resp.status_code == 200
    assert b"Welcome, Alex Tan!" in reg_resp.data

    # Even if someone tries to pass a spoofed name/email in POST, server uses logged-in User
    post_resp = client.post(
        "/comments/add",
        data={
            "name": "Spoofed Name",
            "email": "spoof@example.com",
            "subject": "Great Portfolio",
            "message": "Love the tabletop playing-card interface!",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Alex Tan" in post_resp.data
    assert b"Love the tabletop playing-card interface!" in post_resp.data

    with app.app_context():
        user = User.query.filter_by(username="alextan").first()
        assert user is not None
        comment = Comment.query.first()
        assert comment is not None
        assert comment.author_name == "Alex Tan"
        assert comment.author_email == "alex@example.com"

    # Regular visitor must still be blocked from admin routes
    admin_resp = client.post(
        "/projects/add", data={"title": "Test", "description": "Desc"}
    )
    assert admin_resp.status_code == 302
    assert "/login" in admin_resp.location


def test_registered_user_login_and_logout(client):
    client.post(
        "/register",
        data={
            "display_name": "Siti Nur",
            "username": "sitinur",
            "email": "siti@example.com",
            "password": "mypassword123",
            "confirm_password": "mypassword123",
        },
    )
    logout_resp = client.post("/logout", follow_redirects=True)
    assert logout_resp.status_code == 200
    assert b"You have logged out." in logout_resp.data

    # After logout, posting a comment is blocked again
    blocked_resp = client.post("/", data={"message": "Should fail"})
    assert blocked_resp.status_code == 302
    assert "/login" in blocked_resp.location

    # Log back in
    login_resp = client.post(
        "/login",
        data={"username": "sitinur", "password": "mypassword123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    assert b"Welcome back, Siti Nur!" in login_resp.data


def test_admin_add_project_requires_login(client):
    response = client.post(
        "/projects/add", data={"title": "Test", "description": "Desc"}
    )
    assert response.status_code == 302
    assert "/login" in response.location
