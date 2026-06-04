from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

from typing import List

import uuid

import models
import schemas

from database import engine, SessionLocal


# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()


# Static Files
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# Templates
templates = Jinja2Templates(directory="templates")


# Home Page
@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request
        }
    )


# Mobile Recharge Page
@app.get("/mobile-recharge", response_class=HTMLResponse)
def mobile_recharge(request: Request):

    return templates.TemplateResponse(
        "mobile.html",
        {
            "request": request
        }
    )


# Show Plans By Mobile Number
@app.get("/plans-by-mobile/{mobile}",
         response_class=HTMLResponse)
def plans_by_mobile(
    request: Request,
    mobile: str
):

    db: Session = SessionLocal()

    # Auto detect operator
    if mobile.startswith("9"):

        operator = "Jio"

    elif mobile.startswith("8"):

        operator = "Airtel"

    else:

        operator = "Vodafone"

    # Fetch plans
    plans = db.query(models.Plan).filter(
        models.Plan.operator == operator
    ).all()

    return templates.TemplateResponse(
        "plans.html",
        {
            "request": request,
            "plans": plans,
            "mobile": mobile,
            "operator": operator
        }
    )


# Payment Page
@app.get(
    "/payment-page/{plan_id}/{mobile}",
    response_class=HTMLResponse
)
def payment_page(
    request: Request,
    plan_id: int,
    mobile: str
):

    db: Session = SessionLocal()

    plan = db.query(models.Plan).filter(
        models.Plan.id == plan_id
    ).first()

    if not plan:

        return {
            "message": "Plan not found"
        }

    return templates.TemplateResponse(
        "payment.html",
        {
            "request": request,
            "plan": plan,
            "mobile": mobile
        }
    )


# Add Recharge Manually
@app.post("/recharge/")
def create_recharge(
    recharge: schemas.RechargeCreate
):

    db: Session = SessionLocal()

    new_recharge = models.Recharge(
        mobile_number=recharge.mobile_number,
        operator=recharge.operator,
        plan_name=recharge.plan_name,
        amount=recharge.amount
    )

    db.add(new_recharge)

    db.commit()

    db.refresh(new_recharge)

    return {
        "message": "Recharge Successful",
        "data": new_recharge
    }


# Get All Recharges
@app.get("/recharges/")
def get_recharges():

    db: Session = SessionLocal()

    recharges = db.query(
        models.Recharge
    ).all()

    return recharges


# Add Telecom Plans
@app.post("/plans/")
def create_plans(
    plans: List[schemas.PlanCreate]
):

    db: Session = SessionLocal()

    new_plans = []

    for plan in plans:

        new_plan = models.Plan(
            operator=plan.operator,
            plan_name=plan.plan_name,
            price=plan.price,
            validity=plan.validity
        )

        db.add(new_plan)

        new_plans.append(new_plan)

    db.commit()

    for plan in new_plans:
        db.refresh(plan)

    return {
        "message": "Plans Added Successfully",
        "data": new_plans
    }


# Get Plans By Operator
@app.get("/plans/{operator_name}")
def get_plans_by_operator(
    operator_name: str
):

    db: Session = SessionLocal()

    plans = db.query(models.Plan).filter(
        models.Plan.operator == operator_name
    ).all()

    return plans


# Get Single Plan
@app.get("/plan/{plan_id}")
def get_plan(plan_id: int):

    db: Session = SessionLocal()

    plan = db.query(models.Plan).filter(
        models.Plan.id == plan_id
    ).first()

    if not plan:

        return {
            "message": "Plan not found"
        }

    return plan


# Recharge Page
@app.get(
    "/recharge-page/{plan_id}",
    response_class=HTMLResponse
)
def recharge_page(
    request: Request,
    plan_id: int
):

    db: Session = SessionLocal()

    plan = db.query(models.Plan).filter(
        models.Plan.id == plan_id
    ).first()

    return templates.TemplateResponse(
        "recharge.html",
        {
            "request": request,
            "plan": plan
        }
    )


# Recharge Using Selected Plan
@app.post("/recharge/by-plan/")
def recharge_by_plan(
    data: schemas.RechargeByPlan
):

    db: Session = SessionLocal()

    # Find selected plan
    plan = db.query(models.Plan).filter(
        models.Plan.id == data.plan_id
    ).first()

    if not plan:

        return {
            "message": "Plan not found"
        }

    # Find bank account
    account = db.query(models.BankAccount).filter(
        
        models.BankAccount.bank_name == data.bank_name,
        models.BankAccount.pin == data.pin
    ).first()

    # Invalid bank details
    if not account:

        return {
            "message": "Invalid bank details"
        }

    # Check bank balance
    if account.account_balance < plan.price:

        return {
            "message": "Insufficient Balance"
        }

    # Deduct balance
    account.account_balance -= plan.price

    # Create recharge
    new_recharge = models.Recharge(
        mobile_number=data.mobile_number,
        operator=plan.operator,
        plan_name=plan.plan_name,
        amount=plan.price,
        bank_name=data.bank_name,
        status="Success"
    )

    db.add(new_recharge)

    db.commit()

    db.refresh(new_recharge)

    return {
        "message": "Recharge Successful",

        "recharge": {
            "mobile_number": new_recharge.mobile_number,
            "operator": new_recharge.operator,
            "plan_name": new_recharge.plan_name,
            "amount": new_recharge.amount
        }
    }


# Bulk Plans
@app.post("/bulk-plans/")
def create_bulk_plans(
    plans: List[schemas.PlanCreate]
):

    db: Session = SessionLocal()

    all_plans = []

    for plan in plans:

        new_plan = models.Plan(
            operator=plan.operator,
            plan_name=plan.plan_name,
            price=plan.price,
            validity=plan.validity
        )

        db.add(new_plan)

        all_plans.append(new_plan)

    db.commit()

    return {
        "message": "All Plans Added Successfully",
        "total_plans_added": len(all_plans)
    }


# Filter Recharges By Operator
@app.get("/recharges/operator/{operator_name}")
def get_recharges_by_operator(
    operator_name: str
):

    db: Session = SessionLocal()

    recharges = db.query(
        models.Recharge
    ).filter(
        models.Recharge.operator == operator_name
    ).all()

    return recharges


# Delete Recharge
@app.delete("/recharge/{recharge_id}")
def delete_recharge(
    recharge_id: int
):

    db: Session = SessionLocal()

    recharge = db.query(
        models.Recharge
    ).filter(
        models.Recharge.id == recharge_id
    ).first()

    if not recharge:

        return {
            "message": "Recharge not found"
        }

    db.delete(recharge)

    db.commit()

    return {
        "message": "Recharge deleted successfully"
    }


# Create Bank Account
@app.post("/bank-account/")
def create_bank_account(
    data: schemas.BankAccountCreate
):

    db: Session = SessionLocal()

    new_account = models.BankAccount(
        mobile_number=data.mobile_number,
        account_holder=data.account_holder,
        bank_name=data.bank_name,
        account_number=data.account_number,
        account_balance=data.account_balance,
        pin=data.pin
    )

    db.add(new_account)

    db.commit()

    db.refresh(new_account)

    return {
        "message": "Bank account created successfully",
        "data": new_account
    }


# Create Billing
@app.post("/billing/")
def create_billing(
    bill: schemas.BillingCreate
):

    db: Session = SessionLocal()

    transaction = str(uuid.uuid4())

    new_bill = models.Billing(
        customer_id=bill.customer_id,
        mobile_number=bill.mobile_number,
        amount=bill.amount,
        payment_status="Paid",
        transaction_id=transaction
    )

    db.add(new_bill)

    db.commit()

    db.refresh(new_bill)

    return {
        "message": "Payment Successful",
        "billing": {
            "transaction_id": new_bill.transaction_id,
            "amount": new_bill.amount,
            "payment_status": new_bill.payment_status
        }
    }


# Get All Billings
@app.get("/billings/")
def get_billings():

    db: Session = SessionLocal()

    billings = db.query(
        models.Billing
    ).all()

    return {
        "message": "Billing Details",
        "data": billings
    }


# Recharge History
@app.get("/recharge-history/")
def recharge_history():

    db: Session = SessionLocal()

    history = db.query(
        models.Recharge
    ).all()

    return history