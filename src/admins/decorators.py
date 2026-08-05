from functools import wraps
from sanic import text

from src.admins.utils import check_jwt_token

def admin_protected(wrapped):
    def decorator(f):
        @wraps(f)
        async def decorated_function(request, *args, **kwargs):
            token = request.token
            admin_id = check_jwt_token(token)

            if admin_id:
                request.ctx.admin_id = admin_id
                response = await f(request, *args, **kwargs)
                return response
            else:
                return text("You are unauthorized.", 401)

        return decorated_function

    return decorator(wrapped)
