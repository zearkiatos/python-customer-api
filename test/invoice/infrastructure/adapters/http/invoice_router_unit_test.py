from unittest.mock import create_autospec, patch
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.invoice.application.InvoiceUseCases import InvoiceUseCases
from src.invoice.application.dto.invoice_request import InvoiceRequest
from src.invoice.application.dto.invoice_response import InvoiceResponse
from src.invoice.infrastructure.adapters.inbound.http.router import router


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    with TestClient(app) as test_client:
        yield test_client


def test_given_valid_invoice_when_created_then_returns_invoice(client):
    customer_id = "00000000-0000-0000-0000-000000000001"
    transaction_id = "00000000-0000-0000-0000-000000000002"
    request = {
        "name": "Invoice",
        "customer_id": customer_id,
        "transactions": [transaction_id],
    }
    expected = {
        "id": "invoice-1",
        **request,
        "total": 100,
    }
    use_cases = create_autospec(InvoiceUseCases, instance=True)
    use_cases.create_invoice.return_value = InvoiceResponse(**expected)

    with patch(
        "src.invoice.infrastructure.adapters.inbound.http.router.InvoiceUseCases",
        return_value=use_cases,
    ) as constructor:
        response = client.post("/invoices", json=request)

    assert response.status_code == 200
    assert response.json() == expected
    constructor.assert_called_once_with(None, None)
    use_cases.create_invoice.assert_called_once_with(
        InvoiceRequest(
            name="Invoice",
            customer_id=UUID(customer_id),
            transactions=[UUID(transaction_id)],
        )
    )


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Invoice", "customer_id": "invalid", "transactions": []},
        {"name": "Invoice", "customer_id": "00000000-0000-0000-0000-000000000001"},
    ],
)
def test_given_invalid_invoice_when_created_then_returns_422(client, payload):
    with patch(
        "src.invoice.infrastructure.adapters.inbound.http.router.InvoiceUseCases"
    ) as constructor:
        response = client.post("/invoices", json=payload)

    assert response.status_code == 422
    constructor.assert_not_called()
