import logging

import pytest
from fastapi.testclient import TestClient
from src.app import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from src.database import Base, get_db
from src.models import TaskModel

# N'affiche pas chaque requête HTTP du client de test sous les tests en échec
logging.getLogger("httpx2").setLevel(logging.WARNING)


@pytest.fixture(scope="session")
def setup_test_database():
    """Crée une base de données SQLite isolée pour les tests."""
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture(autouse=True)
def clear_test_data(setup_test_database):
    """Vide les tâches avant et après chaque test."""
    db = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=setup_test_database,
    )()
    try:
        db.query(TaskModel).delete()
        db.commit()
        yield
        db.query(TaskModel).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture
def client(setup_test_database):
    """
    Fournit un client HTTP de test pour appeler l'API.

    Utilisation dans un test :
        def test_quelque_chose(client):
            response = client.get("/tasks")
            assert response.status_code == 200
    """
    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=setup_test_database,
    )

    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        # Ne pas entrer dans le lifespan pour éviter d'initialiser la vraie DB.
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def pytest_configure(config):
    """Enregistre les markers personnalisés"""
    config.addinivalue_line(
        "markers",
        "e2e: mark test as end-to-end test (slow)"
    )

