from unittest.mock import create_autospec

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.core.dependencies import get_transaction_use_cases
from src.transaction.application.TransactionUseCases import TransactionUseCases
from src.transaction.application.dto.transaction_request import TransactionRequest
from src.transaction.application.dto.transaction_response import TransactionResponse
from src.transaction.application.errorHandler.customer_not_found_exception import CustomerNotFoundException
from src.transaction.infrastructure.adapters.inbound.http.router import router


@pytest.fixture
def client_and_use_cases():
    app = FastAPI()
    app.include_router(router)
    use_cases = create_autospec(TransactionUseCases, instance=True)
    app.dependency_overrides[get_transaction_use_cases] = lambda: use_cases
    with TestClient(app) as client:
        yield client, use_cases
    app.dependency_overrides.clear()


def test_given_valid_transaction_when_created_then_returns_transaction(client_and_use_cases):
    client, use_cases = client_and_use_cases
    request = {"amount": 100, "description": "Purchase", "customer_id": "customer-1"}
    expected = {"id": "transaction-1", **request, "amount": "100"}
    use_cases.create_transaction.return_value = TransactionResponse(**expected)

    response = client.post("/transactions", json=request)

    assert response.status_code == 201
    assert response.json() == expected
    use_cases.create_transaction.assert_called_once_with(TransactionRequest(**request))


def test_given_unknown_customer_when_transaction_created_then_returns_404(client_and_use_cases):
    client, use_cases = client_and_use_cases
    request = {"amount": 100, "description": "Purchase", "customer_id": "missing"}
    use_cases.create_transaction.side_effect = CustomerNotFoundException("missing")

    response = client.post("/transactions", json=request)

    assert response.status_code == 404
    assert response.json() == {"error": "Customer with id missing not found"}
    use_cases.create_transaction.assert_called_once_with(TransactionRequest(**request))


def test_given_invalid_transaction_when_created_then_returns_422(client_and_use_cases):
    client, use_cases = client_and_use_cases

    response = client.post(
        "/transactions",
        json={"amount": "invalid", "description": "Purchase", "customer_id": "customer-1"},
    )

    assert response.status_code == 422
    use_cases.create_transaction.assert_not_called()


@pytest.mark.parametrize(
    ("params", "skip", "limit"),
    [({}, 0, 10), ({"skip": 5, "limit": 2}, 5, 2)],
)
def test_given_pagination_when_transactions_requested_then_passes_parameters(
    client_and_use_cases, params, skip, limit,
):
    client, use_cases = client_and_use_cases
    transaction = {
        "id": "transaction-1",
        "amount": "100",
        "description": "Purchase",
        "customer_id": "customer-1",
    }
    expected = {"pages": 1, "count": 1, "transactions": [transaction]}
    use_cases.get_transactions.return_value = {
        **expected,
        "transactions": [TransactionResponse(**transaction)],
    }

    response = client.get("/transactions", params=params)

    assert response.status_code == 200
    assert response.json() == expected
    use_cases.get_transactions.assert_called_once_with(skip=skip, limit=limit)


def test_given_invalid_pagination_when_transactions_requested_then_returns_422(client_and_use_cases):
    client, use_cases = client_and_use_cases

    response = client.get("/transactions", params={"skip": "invalid"})

    assert response.status_code == 422
    use_cases.get_transactions.assert_not_called()
