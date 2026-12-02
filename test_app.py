import pytest
from app import app, db, Comment, seed_database


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_portfolio.db"
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_file}"
    with app.app_context():
        db.engine.dispose()
        db.create_all()
        seed_database()
        yield app.test_client()
        db.session.remove()
        db.engine.dispose()


def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Hanita Binte Ab Hamid" in response.data
    assert b"Hi, I&#39;m Hanita!" in response.data or b"Hi, I'm Hanita!" in response.data
    assert b"Temasek Polytechnic" in response.data
    assert b"February 2027" in response.data
    assert b"profile.jpg" in response.data
    assert b"Visitor Notes &amp; Comments" in response.data


def test_comment_submission_persists(client):
    response = client.post(
        "/",
        data={
            "name": "Reviewer",
            "email": "reviewer@example.com",
            "subject": "Great Portfolio",
            "message": "Love the tabletop playing-card interface!",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Reviewer" in response.data
    assert b"Love the tabletop playing-card interface!" in response.data
    with app.app_context():
        assert Comment.query.filter_by(author_name="Reviewer").count() == 1


def test_admin_add_project_requires_login(client):
    response = client.post("/projects/add", data={"title": "Test", "description": "Desc"})
    assert response.status_code == 302
    assert "/login" in response.location
