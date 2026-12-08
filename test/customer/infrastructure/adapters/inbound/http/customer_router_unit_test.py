from unittest.mock import create_autospec

from fastapi import FastAPI
from http import HTTPStatus as HttpStatus
from fastapi.testclient import TestClient
from faker import Faker

from src.core.dependencies import get_customer_use_cases
from src.customer.application.CustomerUseCases import CustomerUseCases
from src.customer.application.dto.customer_response import CustomerResponse
from src.customer.application.errorHandler.CustomerEmailAlreadyExistsException import CustomerEmailAlreadyExistsException
from src.customer.domain.model.CustomerPlan import CustomerPlanStatus
from src.customer.infrastructure.adapters.inbound.http.router import router

app = FastAPI()
app.include_router(router)

def test_given_a_customer_when_request_then_it_should_be_save_a_customer():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fakeResponse = {
        "id": Faker().uuid4(),
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": str(Faker().random_int(min=18, max=99))
    }
    use_cases.create_customer.return_value = CustomerResponse(
        id=fakeResponse["id"],
        name=fakeResponse["name"],
        description=fakeResponse["description"],
        email=fakeResponse["email"],
        age=str(fakeResponse["age"])
    )
    client = TestClient(app)
    response = client.post(
        "/customers",
        json={
            "name": fakeResponse["name"],
            "description": fakeResponse["description"],
            "email": fakeResponse["email"],
            "age": int(fakeResponse["age"])
        }
    )
    assert response.status_code == HttpStatus.CREATED
    assert response.json() == fakeResponse

def test_given_a_customer_when_request_then_it_should_return_bad_request():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    client = TestClient(app)
    response = client.post(
        "/customers",
        json={
            "name": Faker().name(),
            "description": Faker().sentence(),
            "email": "invalid-email",
            "age": Faker().random_int(min=18, max=99)
        }
    )
    assert response.status_code == HttpStatus.UNPROCESSABLE_CONTENT


def test_given_a_customer_when_the_email_already_exists_then_it_should_return_conflict():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fakeResponse = {
        "id": Faker().uuid4(),
        "description": Faker().sentence(),
        "name": Faker().name(),
        "email": Faker().email(),
        "age": Faker().random_int(min=18, max=99)
    }
    use_cases.create_customer.side_effect = CustomerEmailAlreadyExistsException(fakeResponse['email'])
    client = TestClient(app)
    response = client.post(
        "/customers",
        json={
            "name": fakeResponse["name"],
            "description": fakeResponse["description"],
            "email": fakeResponse["email"],
            "age": fakeResponse["age"]
        }
    )
    assert response.status_code == HttpStatus.CONFLICT
    assert response.json() == {"detail": f"Customer with email {fakeResponse['email']} already exists."}

def test_given_a_customer_when_request_then_it_should_return_internal_server_error():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fakeResponse = {
        "id": Faker().uuid4(),
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": Faker().random_int(min=18, max=99)
    }
    use_cases.create_customer.side_effect = Exception("Internal server error")
    client = TestClient(app)
    response = client.post(
        "/customers",
        json={
            "name": fakeResponse["name"],
            "description": Faker().sentence(),
            "email": fakeResponse["email"],
            "age": fakeResponse["age"]
        }
    )
    assert response.status_code == HttpStatus.INTERNAL_SERVER_ERROR
    assert response.json() == {"detail": "Internal server error"}

def test_given_a_customer_list_when_request_then_it_should_return_ok():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fakeResponse = [
        {
            "id": Faker().uuid4(),
            "name": Faker().name(),
            "description": Faker().sentence(),
            "email": Faker().email(),
            "age": str(Faker().random_int(min=18, max=99))
        }
        for _ in range(3)
    ]
    use_cases.get_customers.return_value = fakeResponse
    client = TestClient(app)
    response = client.get("/customers")

    assert response.status_code == HttpStatus.OK
    assert response.json() == fakeResponse

def test_given_a_exist_customer_when_it_request_by_id_then_it_should_return_ok():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fakeResponse = {
        "id": Faker().uuid4(),
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": str(Faker().random_int(min=18, max=99))
    }
    use_cases.get_customer_by_id.return_value = fakeResponse
    client = TestClient(app)
    response = client.get(f"/customers/{fakeResponse['id']}")
    assert response.status_code == HttpStatus.OK
    assert response.json() == fakeResponse

def test_given_a_non_exist_customer_when_it_request_by_id_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    message = f"Customer with id {fake_id} not found"
    use_cases.get_customer_by_id.side_effect = Exception(message)
    client = TestClient(app)
    response = client.get(f"/customers/{fake_id}")
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_it_is_deleted_then_it_should_return_ok():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    client = TestClient(app)
    response = client.delete(f"/customers/{fake_id}")
    assert response.status_code == HttpStatus.OK
    assert response.json() == {"message": f"Customer with id {fake_id} deleted successfully"}

def test_given_a_non_exist_customer_when_it_is_deleted_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    message = f"Customer with id {fake_id} not found"
    use_cases.delete_customer.side_effect = Exception(message)
    client = TestClient(app)
    response = client.delete(f"/customers/{fake_id}")
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_it_is_updated_then_it_should_return_ok():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    fake_request = {
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": str(Faker().random_int(min=18, max=99))
    }
    fake_response = {"id": fake_id, **fake_request}
    use_cases.update_customer.return_value = fake_response
    client = TestClient(app)
    response = client.patch(f"/customers/{fake_id}", json=fake_request)
    assert response.status_code == HttpStatus.CREATED

def test_given_a_non_exist_customer_when_it_is_updated_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    fake_request = {
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": str(Faker().random_int(min=18, max=99))
    }
    message = f"Customer with id {fake_id} not found"
    use_cases.update_customer.side_effect = ValueError(message)
    client = TestClient(app)
    response = client.patch(f"/customers/{fake_id}", json=fake_request)
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_it_is_updated_then_it_should_return_conflict():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    fake_request = {
        "name": Faker().name(),
        "description": Faker().sentence(),
        "email": Faker().email(),
        "age": str(Faker().random_int(min=18, max=99))
    }
    message = f"Customer with email {fake_request['email']} already exists."
    use_cases.update_customer.side_effect = CustomerEmailAlreadyExistsException(fake_request["email"])
    client = TestClient(app)
    response = client.patch(f"/customers/{fake_id}", json=fake_request)
    assert response.status_code == HttpStatus.CONFLICT
    assert response.json() == {"detail": message}

def test_given_a_customer_when_it_is_updated_with_invalid_data_then_it_should_return_bad_request():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_id = Faker().uuid4()
    fake_request = {
        "name": "",
        "description": Faker().sentence(),
        "email": "invalid-email",
        "age": "not-a-number"
    }
    client = TestClient(app)
    response = client.patch(f"/customers/{fake_id}", json=fake_request)
    assert response.status_code == HttpStatus.UNPROCESSABLE_CONTENT
    assert "detail" in response.json()

def test_given_a_customer_when_they_request_a_plan_then_it_should_return_the_plan():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_plan = {
        "id": Faker().uuid4(),
        "customer_id": Faker().uuid4(),
        "plan_id": Faker().uuid4(),
        "state": CustomerPlanStatus.ACTIVE.name
    }
    use_cases.subscribe_customer_to_plan.return_value = fake_plan
    client = TestClient(app)
    response = client.post(f"/customers/{fake_plan['customer_id']}/plans/{fake_plan['plan_id']}")
    assert response.status_code == HttpStatus.CREATED
    assert response.json() == fake_plan

def test_given_a_customer_when_they_request_a_plan_that_does_not_exist_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plan_id = Faker().uuid4()
    message = f"Plan with id {fake_plan_id} not found for customer {fake_customer_id}"
    use_cases.subscribe_customer_to_plan.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.post(f"/customers/{fake_customer_id}/plans/{fake_plan_id}")
    
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_they_request_a_plan_for_a_nonexistent_customer_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plan_id = Faker().uuid4()
    message = f"Customer with id {fake_customer_id} not found"
    use_cases.subscribe_customer_to_plan.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.post(f"/customers/{fake_customer_id}/plans/{fake_plan_id}")
    
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_they_have_plans_then_it_should_return_the_plans():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plans = [
        {
            "id": Faker().uuid4(),
            "customer_id": fake_customer_id,
            "plan_id": Faker().uuid4(),
            "state": CustomerPlanStatus.ACTIVE.name
        }
    ]
    use_cases.get_plans_by_customer_id.return_value = fake_plans
    client = TestClient(app)
    
    response = client.get(f"/customers/{fake_customer_id}/plans")
    
    assert response.status_code == HttpStatus.OK
    assert response.json() == fake_plans

def test_given_a_customer_when_they_have_no_plans_then_it_should_return_an_empty_list():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    use_cases.get_plans_by_customer_id.return_value = []
    client = TestClient(app)
    
    response = client.get(f"/customers/{fake_customer_id}/plans")
    
    assert response.status_code == HttpStatus.OK
    assert response.json() == []

def test_given_a_customer_when_they_request_plans_for_a_nonexistent_customer_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    message = f"Customer with id {fake_customer_id} not found"
    use_cases.get_plans_by_customer_id.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.get(f"/customers/{fake_customer_id}/plans")
    
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_they_request_a_plan_for_a_nonexistent_plan_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plan_id = Faker().uuid4()
    message = f"Plan with id {fake_plan_id} not found"
    use_cases.subscribe_customer_to_plan.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.post(f"/customers/{fake_customer_id}/plans/{fake_plan_id}")
    
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"detail": message}

def test_given_a_customer_when_they_want_to_know_their_plan_by_status_then_it_should_return_the_plans():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_status = CustomerPlanStatus.ACTIVE.name
    fake_plans = [
        {
            "id": Faker().uuid4(),
            "customer_id": fake_customer_id,
            "plan_id": Faker().uuid4(),
            "state": fake_status
        }
    ]
    use_cases.get_plans_by_customer_id_and_state.return_value = fake_plans
    client = TestClient(app)
    
    response = client.get(f"/customers/{fake_customer_id}/plans/status?status={str.lower(fake_status)}")

    assert response.status_code == HttpStatus.OK
    assert response.json() == fake_plans

def test_given_a_customer_when_they_request_plans_by_status_for_a_nonexistent_status_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_status = "nonexistent_status"
    message = f"Plans with status {fake_status} not found for customer {fake_customer_id}"
    use_cases.get_plans_by_customer_id_and_state.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.get(f"/customers/{fake_customer_id}/plans/status?status={str.lower(fake_status)}")
    
    assert response.status_code == HttpStatus.UNPROCESSABLE_CONTENT

def test_given_a_customer_when_they_want_to_update_their_plan_then_it_should_return_the_updated_plan():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plan_id = Faker().uuid4()
    fake_update_data = {
        "plan_update": CustomerPlanStatus.INACTIVE.value
    }
    fake_updated_plan = {
        "id": fake_plan_id,
        "customer_id": fake_customer_id,
        "plan_id": Faker().uuid4(),
        "state": fake_update_data["plan_update"]
    }
    use_cases.subscribe_customer_plan_update.return_value = fake_updated_plan
    client = TestClient(app)
    
    response = client.patch(f"/customers/{fake_customer_id}/plans/{fake_plan_id}", params=fake_update_data)
    
    assert response.status_code == HttpStatus.OK
    assert response.json() == fake_updated_plan

def test_given_a_customer_when_they_request_to_update_a_nonexistent_plan_then_it_should_return_not_found():
    use_cases = create_autospec(CustomerUseCases, instance=True)
    app.dependency_overrides[get_customer_use_cases] = lambda: use_cases
    fake_customer_id = Faker().uuid4()
    fake_plan_id = Faker().uuid4()
    fake_update_data = {
        "plan_update": CustomerPlanStatus.INACTIVE.value
    }
    message = f"Plan {fake_plan_id} not found for customer {fake_customer_id}"
    use_cases.subscribe_customer_plan_update.side_effect = ValueError(message)
    client = TestClient(app)
    
    response = client.patch(f"/customers/{fake_customer_id}/plans/{fake_plan_id}", params=fake_update_data)
    
    assert response.status_code == HttpStatus.NOT_FOUND