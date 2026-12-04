def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
def test_cors_allows_local_frontend(client):
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET"
        }
    )

    assert response.status_code == 200

    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:5173"
    )
def test_process_time_header_exists(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert "X-Process-Time" in response.headers

    process_time = float(
        response.headers["X-Process-Time"]
    )

    assert process_time >= 0