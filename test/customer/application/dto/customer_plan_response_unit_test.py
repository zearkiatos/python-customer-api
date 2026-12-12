import pytest
from pydantic import ValidationError

from src.customer.application.dto.customer_plan_response import CustomerPlanResponse


@pytest.fixture
def valid_plan_data() -> dict:
    return {
        "id": "subscription-1",
        "customer_id": "customer-1",
        "plan_id": "plan-1",
        "state": "ACTIVE",
    }


def test_given_valid_data_when_creating_response_then_fields_are_returned(
    valid_plan_data: dict,
) -> None:
    response = CustomerPlanResponse(**valid_plan_data)

    assert response.model_dump() == valid_plan_data


@pytest.mark.parametrize("field", ["id", "customer_id", "plan_id", "state"])
def test_given_missing_field_when_creating_response_then_validation_fails(
    valid_plan_data: dict, field: str,
) -> None:
    del valid_plan_data[field]

    with pytest.raises(ValidationError) as exc_info:
        CustomerPlanResponse(**valid_plan_data)

    assert any(
        error["loc"] == (field,) and error["type"] == "missing"
        for error in exc_info.value.errors()
    )


@pytest.mark.parametrize("field", ["id", "customer_id", "plan_id", "state"])
def test_given_non_string_field_when_creating_response_then_validation_fails(
    valid_plan_data: dict, field: str,
) -> None:
    valid_plan_data[field] = None

    with pytest.raises(ValidationError) as exc_info:
        CustomerPlanResponse(**valid_plan_data)

    assert any(error["loc"] == (field,) for error in exc_info.value.errors())