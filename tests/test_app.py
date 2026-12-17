from app.db import init_db


def test_rnf01_arrel_redirigeix_a_dashboard(client):
    resposta = client.get("/")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/dashboard"


def test_identificador_fora_de_rang_retorna_404(app, client):
    with app.app_context():
        init_db()

    for ruta in ("/moviments", "/categories"):
        assert client.get(f"{ruta}/{10**20}/editar").status_code == 404
        assert client.post(f"{ruta}/{10**20}/esborrar").status_code == 404


def test_rnf06_menu_inclou_pressupostos_i_objectius(app, client):
    with app.app_context():
        init_db()

    cos = client.get("/categories").get_data(as_text=True)

    assert '<a href="/pressupostos">Pressupostos</a>' in cos
    assert '<a href="/objectius">Objectius</a>' in cos
