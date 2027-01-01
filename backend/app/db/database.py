from collections.abc import Generator

from sqlalchemy import URL, create_engine, event, make_url
from sqlalchemy.orm import (
    DeclarativeBase,
    Session,
    sessionmaker,
)

from app.core.config import PROJECT_ROOT, settings

class Base(DeclarativeBase):
    pass

def create_database_engine(database_url=None):
    if database_url is None:
        database_url = settings.database_url

    if database_url is None:
        database_url = URL.create(
            "sqlite",
            database=str(PROJECT_ROOT / "llm_studio.db"),
        )   

    parsed_url = make_url(database_url) 
    connect_args = {}

    if parsed_url.drivername.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    database_engine = create_engine(
        database_url,
        connect_args=connect_args,
    )

    if parsed_url.drivername.startswith("sqlite"):

        @event.listens_for(database_engine, "connect")
        def enable_sqlite_foreign_keys(
            dbapi_connection,
            connection_record,
        ):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return database_engine

engine = create_database_engine()

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()  

def create_tables():
     Base.metadata.create_all(bind=engine)
   