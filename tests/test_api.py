import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # отдельная временная база на каждый тест
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as client:   # with запускает lifespan и создаёт таблицы
        client.post("/products", json={"sku": "A-100", "name": "Кружка"})
        yield client


def test_receive(client):
    response = client.post("/products/A-100/receive", json={"qty": 10})

    assert response.status_code == 200
    assert response.json()["qty"] == 10

def test_ship(client):
    client.post("/products/A-100/receive", json={"qty": 10})
    response = client.post("/products/A-100/ship", json={"qty": 3})

    assert response.status_code == 200
    assert response.json()["qty"] == 7

def test_ship_too_much(client):
    client.post("/products/A-100/receive", json={"qty": 5})
    response = client.post("/products/A-100/ship", json={"qty": 20})

    assert response.status_code == 409

     # Проверяем через GET /products, что остаток остался 5
    products = client.get("/products").json()
    assert products[0]["qty"] == 5

    # Проверяем что в истории осталась только 1 запись (приёмка)
    history = client.get("/products/A-100/history").json()
    assert len(history) == 1