import pytest
from pydantic import ValidationError
from faker import Faker

from src.customer.application.dto.customer_request import CustomerRequest


@pytest.fixture
def valid_customer_data() -> dict:
    fake = Faker()
    fake.seed_instance(42)
    return {
        "name": fake.name(),
        "description": fake.sentence(),
        "email": fake.ascii_free_email(),
        "age": fake.random_int(min=18, max=99),
    }


def test_given_valid_data_when_creating_request_then_fields_are_accepted(
    valid_customer_data: dict,
) -> None:
    request = CustomerRequest(**valid_customer_data)

    assert request.model_dump() == valid_customer_data


def test_given_null_description_when_creating_request_then_it_is_accepted(
    valid_customer_data: dict,
) -> None:
    valid_customer_data["description"] = None

    request = CustomerRequest(**valid_customer_data)

    assert request.description is None


@pytest.mark.parametrize("email", ["not-an-email", "ana@", ""])
def test_given_invalid_email_when_creating_request_then_validation_fails(
    valid_customer_data: dict, email: str,
) -> None:
    valid_customer_data["email"] = email

    with pytest.raises(ValidationError) as exc_info:
        CustomerRequest(**valid_customer_data)

    assert any(error["loc"] == ("email",) for error in exc_info.value.errors())


@pytest.mark.parametrize("field", ["name", "description", "email", "age"])
def test_given_missing_field_when_creating_request_then_validation_fails(
    valid_customer_data: dict, field: str,
) -> None:
    del valid_customer_data[field]

    with pytest.raises(ValidationError) as exc_info:
        CustomerRequest(**valid_customer_data)

    assert any(
        error["loc"] == (field,) and error["type"] == "missing"
        for error in exc_info.value.errors()
    )


def test_given_invalid_age_when_creating_request_then_validation_fails(
    valid_customer_data: dict,
) -> None:
    valid_customer_data["age"] = "not-a-number"

    with pytest.raises(ValidationError) as exc_info:
        CustomerRequest(**valid_customer_data)

    assert any(error["loc"] == ("age",) for error in exc_info.value.errors())