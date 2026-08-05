from sanic.response import json
from sanic import Blueprint
from sanic_ext import validate
from src.accounts.repo import AccountRepo
from src.accounts.schemas import AccountResponse
from src.accounts.services import AccountServices
from src.admins.decorators import admin_protected
from src.admins.repo import AdminRepo
from src.admins.schemas import AdminLogin, AdminResponse, AdminUsersQueryParams
from src.admins.services import AdminServices
from src.db import session_factory
from src.custom_types import Err
from src.users.repo import UserRepo
from src.users.schemas import UserAccountsQueryParams, UserCreateParams, UserResponse, UserUpdateParams
from src.users.services import UserServices

admin_routes = Blueprint("admins", url_prefix="admins")

@admin_routes.before_server_start
async def setup_user_services(app, _):
    admin_repo = AdminRepo(session_factory=session_factory)
    user_repo = UserRepo(session_factory=session_factory)
    account_repo = AccountRepo(session_factory=session_factory)
    admin_services = AdminServices(admin_repo=admin_repo)
    user_services = UserServices(user_repo=user_repo)
    account_services = AccountServices(account_repo=account_repo)
    app.ext.dependency(admin_services)
    app.ext.dependency(user_services)
    app.ext.dependency(account_services)

@admin_routes.post("/login")
@validate(json=AdminLogin)
async def login(request, body: AdminLogin, admin_services: AdminServices):
    token_result = await admin_services.login(
        email=body.email,
        password=body.password,
    )
    if isinstance(token_result, Err):
        raise token_result.error

    return json({"token": token_result.value})


@admin_routes.get("/me")
@admin_protected
async def me(request, admin_services: AdminServices):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

    admin_response = AdminResponse.model_validate(admin_result.value)
    return json(admin_response.model_dump())

@admin_routes.post("/create_user")
@admin_protected
@validate(json=UserCreateParams)
async def create_user(
    request,
    body: UserCreateParams,
    admin_services: AdminServices,
    user_services: UserServices,
):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

    user_create_result = await user_services.create_user(
        email=body.email,
        password=body.password,
        name=body.name,
    )
    if isinstance(user_create_result, Err):
        return user_create_result.error

    user_response = UserResponse.model_validate(user_create_result.value)
    return json(user_response.model_dump())

@admin_routes.delete("/delete_user/<user_id:int>")
@admin_protected
async def delete_user(
    request,
    user_id: int,
    admin_services: AdminServices,
    user_services: UserServices,
):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

    user_delete_result = await user_services.delete_user(user_id)
    if isinstance(user_delete_result, Err):
        raise user_delete_result.error

    return json({"message": f"user {user_id} deleted"})

@admin_routes.patch("/update_user/<user_id:int>")
@admin_protected
@validate(json=UserUpdateParams)
async def update_user(
    request,
    user_id: int,
    body: UserUpdateParams,
    admin_services: AdminServices,
    user_services: UserServices,
):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

    user_update_result = await user_services.update_user(
        id=user_id,
        email=body.email,
        password=body.password,
        name=body.name,
    )
    if isinstance(user_update_result, Err):
        raise user_update_result.error

    user_response = UserResponse.model_validate(user_update_result.value)
    return json(user_response.model_dump())

@admin_routes.get("/users")
@admin_protected
@validate(query=AdminUsersQueryParams)
async def users(
    request,
    admin_services: AdminServices,
    user_services: UserServices,
    query: AdminUsersQueryParams,
):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

    users_result = await user_services.get_users(
        offset=query.offset,
        limit=query.limit,
    )
    if isinstance(users_result, Err):
        raise users_result.error

    users_response = [
        UserResponse.model_validate(user).model_dump()
        for user
        in users_result.value
    ]

    return json(users_response)

@admin_routes.get("/user_accounts/<user_id:int>")
@admin_protected
@validate(query=UserAccountsQueryParams)
async def user_accounts(
    request,
    user_id: int,
    admin_services: AdminServices,
    user_services: UserServices,
    account_services: AccountServices,
    query: UserAccountsQueryParams,
):
    admin_id = request.ctx.admin_id
    admin_result = await admin_services.get_admin(admin_id)
    if isinstance(admin_result, Err):
        raise admin_result.error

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
