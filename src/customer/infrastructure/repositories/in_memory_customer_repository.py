from uuid import uuid4
from src.customer.application.dto.customer_plan_response import CustomerPlanResponse
from src.customer.domain.model.CustomerPlan import CustomerPlan, CustomerPlanStatus
from src.customer.domain.model.Customer import Customer
from src.customer.domain.repositories.customer_repository import CustomerRepository
from src.shared.utils.criterial.CompareOperator import CompareOperator
from src.shared.utils.criterial.Filter import Filter

class InMemoryCustomerRepository(CustomerRepository):
    def __init__(self):
        self.customers: list[Customer] = []
        self.customer_plans: list[CustomerPlan] = []

    def get(self) -> list[Customer]:
        return self.customers

    def get_by_id(self, id: str) -> Customer | None:
        for customer in self.customers:
            if customer.id == id:
                return customer
        return None

    def save(self, customer: Customer) -> Customer:
        customer.id = str(uuid4())
            
        self.customers.append(customer)
        return customer

    def delete(self, id: str) -> None:
        self.customers.remove(next(customer for customer in self.customers if customer.id == id))

    def update(self, customer: Customer) -> Customer | None:
        for i, existing_customer in enumerate(self.customers):
            if existing_customer.id == customer.id:
                self.customers[i] = customer
                return customer
        return None

    def subscribe_to_plan(self, customer_id: str, plan_id: str) -> CustomerPlan:
        customer_plan = CustomerPlan(id=str(uuid4()), customer_id=customer_id, plan_id=plan_id)
        self.customer_plans.append(customer_plan)

        return customer_plan

    def get_plans_by_customer_id(self, customer_id: str) -> list[CustomerPlan]:
        return [cp for cp in self.customer_plans if cp.customer_id == customer_id]

    def get_plans_by_filter(self, filters: list[Filter]) -> list[CustomerPlan]:
        plans = self.customer_plans
        for criterion in filters:
            expected = criterion.value
            if criterion.field == "state":
                expected = CustomerPlanStatus[expected.upper()]
            elif criterion.operator == CompareOperator.EQUAL:
                plans = [plan for plan in plans if getattr(plan, criterion.field) == expected]
            elif criterion.operator == CompareOperator.NOT_EQUAL:
                plans = [plan for plan in plans if getattr(plan, criterion.field) != expected]
        return list(plans)

    
    def update_subscription_state(self, customer_id: str, plan_id: str, state: CustomerPlanStatus) -> CustomerPlan:
        for i, customer_plan in enumerate(self.customer_plans):
            if customer_plan.customer_id == customer_id and customer_plan.plan_id == plan_id:
                self.customer_plans[i].state = state
                return self.customer_plans[i]

    def filter_by_criteria(self, filters: list[Filter]) -> list[Customer] | None:
        customers = self.customers
        for criterion in filters:
            expected = criterion.value
            if criterion.operator == CompareOperator.EQUAL:
                customers = [customer for customer in customers if getattr(customer, criterion.field) == expected]
            elif criterion.operator == CompareOperator.NOT_EQUAL:
                customers = [customer for customer in customers if getattr(customer, criterion.field) != expected]
        return list(customers) if customers else None