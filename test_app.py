from app import app, db


def test_homepage_loads():
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.create_all()
        client = app.test_client()
        response = client.get("/")
        assert response.status_code == 200
        assert b"Hanita Binte Ab Hamid" in response.data


def test_admin_add_project_requires_login():
    client = app.test_client()
    response = client.post("/projects/add", data={"title": "Test", "description": "Desc"})
    assert response.status_code == 302
    assert "/login" in response.location