from server import app

def test_basic_test_client():
    request, response = app.test_client.get("/")

    assert request.method.lower() == "get"
    assert response.body == b"Ok"
    assert response.status == 200
