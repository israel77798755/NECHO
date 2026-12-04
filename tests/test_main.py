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
def test_file_upload(client, upload_directory):
    response = client.post(
        "/uploads/",
        files={
            "file": (
                "resume.pdf",
                b"My resume content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 201
    assert response.json()["filename"] == "resume.pdf"
    assert response.json()["size"] == len(b"My resume content")

    stored_filename = response.json()["stored_filename"]
    saved_file = upload_directory / stored_filename

    assert saved_file.exists()
    assert saved_file.read_bytes() == b"My resume content"


def test_upload_rejects_unsupported_file(client):
    response = client.post(
        "/uploads/",
        files={
            "file": (
                "program.exe",
                b"example content",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400


def test_upload_rejects_large_file(client):
    large_content = b"a" * (5 * 1024 * 1024 + 1)

    response = client.post(
        "/uploads/",
        files={
            "file": (
                "large.pdf",
                large_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413