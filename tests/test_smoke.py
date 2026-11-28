def test_api_schema_is_available(client):
    response = client.get("/api/schema/")

    assert response.status_code == 200
