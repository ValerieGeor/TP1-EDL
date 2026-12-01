import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


def normalize_database_url(database_url: str) -> str:
    if database_url.startswith("postgresql://"):
        return database_url.replace(
            "postgresql://", "postgresql+psycopg2://", 1
        )
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace(
            "postgresql+psycopg://", "postgresql+psycopg2://", 1
        )
    return database_url


# Lire l'URL de la base de données depuis les variables d'environnement
DATABASE_URL = normalize_database_url(
    os.getenv("DATABASE_URL", "sqlite:///./taskflow.db")
)

# Configuration du moteur SQLAlchemy
if DATABASE_URL.startswith("sqlite"):
    # SQLite (développement local)
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )  
else:
     # PostgreSQL (production)
    engine = create_engine(
        DATABASE_URL,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True
    )

# Factory de sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles ORM
Base = declarative_base()

def get_db():
    """Générateur qui fournit une session de base de données."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialise la base de données en créant toutes les tables."""
    from . import models # Import des modèles pour créer les tables
    Base.metadata.create_all(bind=engine)

