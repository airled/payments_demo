from sanic.response import json
from sanic import Blueprint
from sanic_ext import validate
from src.accounts.repo import AccountRepo
from src.db import session_factory
from src.custom_types import Err
from src.payments.repo import PaymentRepo
from src.payments.schemas import PaymentCreateParams, PaymentResponse
from src.payments.services import PaymentServices
from src.users.repo import UserRepo

payment_routes = Blueprint("payments", url_prefix="payments")

@payment_routes.before_server_start
async def setup_payment_services(app, _):
    payment_repo = PaymentRepo(session_factory=session_factory)
    user_repo = UserRepo(session_factory=session_factory)
    account_repo = AccountRepo(session_factory=session_factory)
    payment_services = PaymentServices(
        payment_repo=payment_repo,
        user_repo=user_repo,
        account_repo=account_repo,
    )
    app.ext.dependency(payment_services)

@payment_routes.post("/")
@validate(json=PaymentCreateParams)
async def create(
    request,
    body: PaymentCreateParams,
    payment_services: PaymentServices,
):
    payment_create_result = await payment_services.create_payment(
        transaction_id=body.transaction_id,
        user_id=body.user_id,
        user_account_id=body.account_id,
        amount=body.amount,
        signature=body.signature,
    )

    if isinstance(payment_create_result, Err):
        raise payment_create_result.error

    payment_response = PaymentResponse.model_validate(payment_create_result.value)
    return json(payment_response.model_dump(mode="json"))
