from unittest.mock import create_autospec

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.core.dependencies import get_plan_use_cases
from src.plan.application.PlanUseCases import PlanUseCases
from src.plan.application.dto.plan_request import PlanRequest
from src.plan.application.dto.plan_response import PlanResponse
from src.plan.infrastructure.adapters.inbound.http.router import router


@pytest.fixture
def client_and_use_cases():
    app = FastAPI()
    app.include_router(router)
    use_cases = create_autospec(PlanUseCases, instance=True)
    app.dependency_overrides[get_plan_use_cases] = lambda: use_cases
    with TestClient(app) as client:
        yield client, use_cases
    app.dependency_overrides.clear()


def test_given_valid_plan_when_created_then_returns_plan(client_and_use_cases):
    client, use_cases = client_and_use_cases
    request = {"name": "Basic", "description": "Basic plan", "price": 10.0}
    expected = {"id": "plan-1", **request}
    use_cases.create_plan.return_value = PlanResponse(**expected)

    response = client.post("/plans", json=request)

    assert response.status_code == 201
    assert response.json() == expected
    use_cases.create_plan.assert_called_once_with(PlanRequest(**request))


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Basic", "description": "Basic plan", "price": "invalid"},
        {"name": "Basic", "price": 10.0},
    ],
)
def test_given_invalid_plan_when_created_then_returns_422(client_and_use_cases, payload):
    client, use_cases = client_and_use_cases

    response = client.post("/plans", json=payload)

    assert response.status_code == 422
    use_cases.create_plan.assert_not_called()


def test_given_plans_when_requested_then_returns_list(client_and_use_cases):
    client, use_cases = client_and_use_cases
    expected = [{"id": "plan-1", "name": "Basic", "description": "Basic plan", "price": 10.0}]
    use_cases.get_plans.return_value = [PlanResponse(**plan) for plan in expected]

    response = client.get("/plans")

    assert response.status_code == 200
    assert response.json() == expected
    use_cases.get_plans.assert_called_once_with()
