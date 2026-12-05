import pytest
from pydantic import ValidationError
from faker import Faker
from sqlmodel import create_engine

from src.core import dependencies
from src.customer.infrastructure.repositories.sqlite_customer_repository import SqliteCustomerRepository
from src.customer.domain.model.Customer import Customer
from src.core.dependencies import get_session
from test.core.sqlite_schema_unit_test import engine

@pytest.fixture
def session():
    if (
        dependencies.config.ENVIRONMENT != "test"
        or dependencies.config.DEPENDENCY_DATABASE_TYPE != "sqlite"
    ):
        pytest.fail("Environment requirement not met, requiere ENVIRONMENT=test and SQLite")

    dependencies.initialize_sqlite_schema(dependencies.get_engine())
    yield from dependencies.get_session()

@pytest.fixture
def create_valid_customer_data() -> dict:
    fake = Faker()
    fake.seed_instance(42)
    return {
        "name": fake.name(),
        "description": fake.sentence(),
        "email": fake.ascii_free_email(),
        "age": fake.random_int(min=18, max=99),
    }

def test_given_valid_customer_data_when_saving_to_repository_then_it_is_saved(
    session, create_valid_customer_data: dict,
) -> None:
    repository = SqliteCustomerRepository(session)
    customer = Customer(**create_valid_customer_data)

    saved = repository.save(customer)
    assert saved.id is not None

    retrieved = repository.get_by_id(saved.id)

    assert retrieved is not None
    assert retrieved.id == saved.id
    assert retrieved.name == customer.name
    assert retrieved.description == customer.description
    assert retrieved.email == customer.email
    assert retrieved.age == customer.age

def test_given_invalid_customer_data_when_creating_customer_then_validation_error_is_raised(
    create_valid_customer_data: dict,
) -> None:
    create_valid_customer_data["email"] = "invalid_email"
    try:
        Customer(**create_valid_customer_data)
        assert False, "ValidationError was not raised"
    except ValidationError:
        pass

def test_given_invalid_customer_data_when_saving_to_repository_then_validation_error_is_raised(
    session, create_valid_customer_data: dict,
) -> None:
    create_valid_customer_data["email"] = "invalid_email"
    try:
        customer = Customer(**create_valid_customer_data)
        repository = SqliteCustomerRepository(session)
        repository.save(customer)
        assert False, "ValidationError was not raised"
    except ValidationError:
        pass

def test_given_nonexistent_customer_id_when_retrieving_from_repository_then_none_is_returned(
    session,
) -> None:
    repository = SqliteCustomerRepository(session)
    retrieved = repository.get_by_id(9999)  # Assuming this ID does not exist
    assert retrieved is None

def test_given_existing_customer_when_retrieving_from_repository_then_it_is_returned(
    session, create_valid_customer_data: dict,
) -> None:
    repository = SqliteCustomerRepository(session)
    customer = Customer(**create_valid_customer_data)
    saved = repository.save(customer)

    retrieved = repository.get_by_id(saved.id)
    assert retrieved is not None
    assert retrieved.id == saved.id
    assert retrieved.name == customer.name
    assert retrieved.description == customer.description
    assert retrieved.email == customer.email
    assert retrieved.age == customer.age

def test_given_existing_customer_when_deleting_from_repository_then_it_is_removed(
    session, create_valid_customer_data: dict,
) -> None:
    repository = SqliteCustomerRepository(session)
    customer = Customer(**create_valid_customer_data)
    saved = repository.save(customer)

    repository.delete(saved.id)
    retrieved = repository.get_by_id(saved.id)
    assert retrieved is None

def test_given_nonexistent_customer_id_when_deleting_from_repository_then_nothing_happens(
    session,
) -> None:
    repository = SqliteCustomerRepository(session)
    repository.delete(9999)  # Assuming this ID does not exist
    retrieved = repository.get_by_id(9999)
    assert retrieved is None