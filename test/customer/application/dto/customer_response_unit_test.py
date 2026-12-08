from faker import Faker
from src.customer.application.dto.customer_response import CustomerResponse

def test_given_a_customer_response_when_created_then_returns_expected():
    faker = Faker()
    customer_id = faker.uuid4()
    data = {
        "id": customer_id,
        "age": str(faker.random_int(min=18, max=99)),
        "description": faker.sentence(),
        "name": faker.name(),
        "email": faker.email()
    }
    response = CustomerResponse(**data)
    assert response.id == data["id"]
    assert response.name == data["name"]
    assert response.email == data["email"]
    assert response.age == data["age"]
    assert response.description == data["description"]