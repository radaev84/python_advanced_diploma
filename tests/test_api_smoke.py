from typing import Any


def test_route_status(client: Any) -> None:
    """Проверка, что корневой маршрут возвращает код 200."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_get_tweets(client: Any) -> None:
    """Тест для проверки, что маршрут /api/tweets возвращает код 200."""
    response = client.get("/api/tweets", headers={"api-key": "test"})
    assert response.status_code == 200
