from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
from datetime import datetime


class Recharge(Base):

    __tablename__ = "recharges"

    id = Column(Integer, primary_key=True, index=True)

    mobile_number = Column(String, nullable=False)

    operator = Column(String, nullable=False)

    plan_name = Column(String, nullable=False)

    bank_name = Column(String)

    amount = Column(Float, nullable=False)

    status = Column(String, default="Success")

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class Plan(Base):

    __tablename__ = "plans"

    id = Column(Integer, primary_key=True)

    plan_name = Column(String)

    price = Column(Integer)

    operator = Column(String)

    validity = Column(String)


class BankAccount(Base):

    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True, index=True)

    mobile_number = Column(String, unique=True)

    account_holder = Column(String)

    bank_name = Column(String)

    account_number = Column(String, unique=True)

    account_balance = Column(Integer)

    pin = Column(String)


class Billing(Base):

    __tablename__ = "billings"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, nullable=False)

    mobile_number = Column(String, nullable=False)

    amount = Column(Float, nullable=False)

    payment_status = Column(String, default="Success")

    payment_method = Column(String, default="UPI")

    transaction_id = Column(String, nullable=False)