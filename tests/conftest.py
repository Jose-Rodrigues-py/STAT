import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from stat_v2.db.session import get_session
from stat_v2.main import app
from stat_v2.db.models import Base

load_dotenv()

@pytest.fixture(scope="session")
def engine():
    url = os.environ["DATABASE_URL_TEST"]
    database = make_url(url).database
    assert database and database.endswith("_test"), (
        f"Refusing to run: {database!r} is not a test database"
    )
    engine = create_engine(url)
    Base.metadata.drop_all(engine)    # start clean, so tables match the current models
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()      # undo whatever the test wrote
    connection.close()

@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()