def test_rnf01_arrel_redirigeix_a_dashboard(client):
    resposta = client.get("/")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/dashboard"
