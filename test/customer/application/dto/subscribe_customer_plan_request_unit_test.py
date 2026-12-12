from faker import Faker
from src.customer.application.dto.subscribe_customer_plan_request import SubscribeCustomerPlanRequest

def test_given_a_valid_subscribe_customer_when_it_is_declared_then_should_it_create():
    fake = Faker()
    valid_subscribe_customer = {
        "customer_id": fake.uuid4(),
        "plan_id": fake.uuid4()
    }

    result = SubscribeCustomerPlanRequest(**valid_subscribe_customer)

    assert result is not None
    assert result.customer_id == valid_subscribe_customer["customer_id"]
    assert result.plan_id == valid_subscribe_customer["plan_id"]