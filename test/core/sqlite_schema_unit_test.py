import pytest
from sqlalchemy.engine import Engine
from sqlmodel import create_engine

# dependencies registra los modelos, como ocurre en la aplicación.
from src.core.dependencies import initialize_sqlite_schema


@pytest.fixture
def engine():
    engine = create_engine("sqlite:///:memory:")
    yield engine
    engine.dispose()


def test_given_empty_database_when_initialized_then_customer_plans_has_state(
    engine: Engine,
):
    initialize_sqlite_schema(engine)

    with engine.connect() as connection:
        columns = connection.exec_driver_sql(
            "PRAGMA table_info(customer_plans)"
        ).all()

    state = next(column for column in columns if column.name == "state")
    assert state.notnull == 1
    assert state.dflt_value == "'ACTIVE'"


def test_given_legacy_table_when_initialized_then_existing_rows_become_active(
    engine: Engine,
):
    with engine.begin() as connection:
        connection.exec_driver_sql(
            """
            CREATE TABLE customer_plans (
                id VARCHAR PRIMARY KEY,
                customer_id VARCHAR NOT NULL,
                plan_id VARCHAR NOT NULL
            )
            """
        )
        connection.exec_driver_sql(
            """
            INSERT INTO customer_plans (id, customer_id, plan_id)
            VALUES ('subscription-1', 'customer-1', 'plan-1')
            """
        )

    initialize_sqlite_schema(engine)

    with engine.connect() as connection:
        state = connection.exec_driver_sql(
            "SELECT state FROM customer_plans WHERE id = 'subscription-1'"
        ).scalar_one()

    assert state == "ACTIVE"


def test_given_initialized_database_when_initialized_again_then_data_is_preserved(
    engine: Engine,
):
    initialize_sqlite_schema(engine)

    with engine.begin() as connection:
        connection.exec_driver_sql(
            """
            INSERT INTO customer_plans (id, customer_id, plan_id, state)
            VALUES ('subscription-1', 'customer-1', 'plan-1', 'INACTIVE')
            """
        )

    initialize_sqlite_schema(engine)

    with engine.connect() as connection:
        state = connection.exec_driver_sql(
            "SELECT state FROM customer_plans WHERE id = 'subscription-1'"
        ).scalar_one()

    assert state == "INACTIVE"