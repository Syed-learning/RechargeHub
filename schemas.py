from pydantic import BaseModel


class RechargeCreate(BaseModel):

    mobile_number: str

    operator: str

    plan_name: str

    amount: float


class PlanCreate(BaseModel):

    operator: str

    plan_name: str

    price: float

    validity: str


class RechargeByPlan(BaseModel):

    mobile_number: str

    plan_id: int

    bank_name: str

    pin: str


class BillingCreate(BaseModel):

    customer_id: int

    mobile_number: str

    amount: float


class BankAccountCreate(BaseModel):

    mobile_number: str

    account_holder: str

    bank_name: str

    account_number: str

    account_balance: int

    pin: str