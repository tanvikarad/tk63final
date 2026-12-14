from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

#context manager function to get a database session and ensure it is closed after use
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#create_engine function to create a new SQLAlchemy engine instance with the provided database URL
def get_engine(database_url: str = SQLALCHEMY_DATABASE_URL):
    return create_engine(database_url)

#seesionmaker function to create a new sessionmaker instance with the provided engine
def get_sessionmaker(engine):
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
