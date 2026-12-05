from app import app

def test_health_endpoint():
    client = app.test_client()
    response = client.get('/health')
    assert response.status_code == 200
    assert b"UP" in response.data

def test_convert_endpoint():
    client = app.test_client()
    response = client.get('/convert?value=10&from_unit=kg&to_unit=lb')
    assert response.status_code == 200
    assert b"22.05" in response.data