import app as demo


def test_index_responde_200():
    cliente = demo.app.test_client()
    assert cliente.get("/").status_code == 200


def test_hello_responde_200():
    cliente = demo.app.test_client()
    respuesta = cliente.get("/hello?name=Alumno")
    assert respuesta.status_code == 200
    assert b"Hello, Alumno" in respuesta.data


def test_login_correcto():
    cliente = demo.app.test_client()
    respuesta = cliente.post("/login", data={"user": "admin", "pass": "admin123"})
    assert b"Login OK" in respuesta.data


def test_login_incorrecto():
    cliente = demo.app.test_client()
    respuesta = cliente.post("/login", data={"user": "admin", "pass": "malo"})
    assert b"Credenciales invalidas" in respuesta.data
