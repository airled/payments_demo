from sanic import Sanic
from sanic.response import text
from src.admins.routes import admin_routes
from src.payments.routes import payment_routes
from src.users.routes import user_routes

app = Sanic(__name__)
app.blueprint(user_routes)
app.blueprint(admin_routes)
app.blueprint(payment_routes)

@app.get("/")
async def root(request):
    return text("Ok")
