from sanic.response import json
from sanic import Blueprint
from sanic_ext import validate
from src.accounts.repo import AccountRepo
from src.accounts.schemas import AccountResponse
from src.accounts.services import AccountServices
from src.db import session_factory
from src.custom_types import Err
from src.payments.repo import PaymentRepo
from src.payments.schemas import PaymentResponse
from src.payments.services import PaymentServices
from src.users.decorators import user_protected
from src.users.repo import UserRepo
from src.users.schemas import UserAccountsQueryParams, UserLogin, UserPaymentsQueryParams, UserResponse
from src.users.services import UserServices

user_routes = Blueprint("users", url_prefix="users")

@user_routes.before_server_start
async def setup_user_services(app, _):
    user_repo = UserRepo(session_factory=session_factory)
    account_repo = AccountRepo(session_factory=session_factory)
    payment_repo = PaymentRepo(session_factory=session_factory)
    user_services = UserServices(user_repo=user_repo)
    account_services = AccountServices(account_repo=account_repo)
    payment_services = PaymentServices(
        payment_repo=payment_repo,
        user_repo=user_repo,
        account_repo=account_repo,
    )
    app.ext.dependency(user_services)
    app.ext.dependency(account_services)
    app.ext.dependency(payment_services)

@user_routes.post("/login")
@validate(json=UserLogin)
async def login(request, body: UserLogin, user_services: UserServices):
    token_result = await user_services.login(
        email=body.email,
        password=body.password,
    )
    if isinstance(token_result, Err):
        raise token_result.error

    return json({"token": token_result.value})


@user_routes.get("/me")
@user_protected
async def me(request, user_services: UserServices):
    user_id = request.ctx.user_id
    user_result = await user_services.get_user(user_id)
    if isinstance(user_result, Err):
        raise user_result.error

    user_response = UserResponse.model_validate(user_result.value)
    return json(user_response.model_dump())


@user_routes.get("/accounts")
@user_protected
@validate(query=UserAccountsQueryParams)
async def accounts(
    request,
    user_services: UserServices,
    account_services: AccountServices,
    query: UserAccountsQueryParams,
):
    user_id = request.ctx.user_id
    user_result = await user_services.get_user(user_id)
    if isinstance(user_result, Err):
        raise user_result.error

    user = user_result.value
    accounts_result = await account_services.get_all_for_user(
        user_id=user.id,
        offset=query.offset,
        limit=query.limit
    )
    if isinstance(accounts_result, Err):
        raise accounts_result.error

    accounts_response = [
        AccountResponse.model_validate(account).model_dump()
        for account
        in accounts_result.value
    ]

    return json(accounts_response)


@user_routes.get("/payments")
@user_protected
@validate(query=UserPaymentsQueryParams)
async def payments(
    request,
    user_services: UserServices,
    payment_services: PaymentServices,
    query: UserPaymentsQueryParams,
):
    user_id = request.ctx.user_id
    user_result = await user_services.get_user(user_id)
    if isinstance(user_result, Err):
        raise user_result.error

    user = user_result.value
    payments_result = await payment_services.get_all_for_user(
        user_id=user.id,
        offset=query.offset,
        limit=query.limit
    )
    if isinstance(payments_result, Err):
        raise payments_result.error

    payments_response = [
        PaymentResponse.model_validate(payment).model_dump(mode="json")
        for payment
        in payments_result.value
    ]

    return json(payments_response)
