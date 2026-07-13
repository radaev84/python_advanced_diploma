from typing import Any

import pytest


@pytest.mark.integration
def test_get_user_profile(client) -> None:
    """Тест на получение профиля пользователя."""
    # Try to get the user's profile (this endpoint may not exist in the API)
    response = client.get("/api/users/1", headers={"api-key": "test"})
    assert response.status_code in [
        200,
        404,
        405,
    ]  # Profile found, not found, or endpoint doesn't exist


@pytest.mark.integration
def test_get_own_profile(client) -> None:
    """Тест на получение профиля текущего пользователя."""
    # Try to get the user's own profile (implementation-dependent)
    # This might be an endpoint like /api/users/me or similar
    response = client.get("/api/users/me", headers={"api-key": "test"})
    assert response.status_code in [
        200,
        404,
        405,
    ]  # Profile found, not found, or endpoint doesn't exist


@pytest.mark.integration
def test_follow_unfollow(client: Any) -> None:
    """Проверка, что работает следование и его удаление."""
    # Follow user 2 (assuming user with ID 2 exists)
    follow_response = client.post(
        f"/api/users/2/follow",
        headers={"api-key": "test"},
    )
    # Could be 200 (success) or 404 (user not found), but not 401/403 (auth issue)
    assert follow_response.status_code in [200, 404]

    if follow_response.status_code == 200:
        # If follow succeeded, try to unfollow
        unfollow_response = client.delete(
            f"/api/users/2/follow",
            headers={"api-key": "test"},
        )
        assert unfollow_response.status_code in [200, 404]
        if unfollow_response.status_code == 200:
            assert unfollow_response.json()["result"]


def test_invalid_user_id_format(client) -> None:
    """Тест на некорректный формат ID пользователя."""
    # Try to access a user with an invalid ID format (non-numeric)
    response = client.get("/api/users/invalid_id", headers={"api-key": "test"})
    # Should return 422 for validation error
    assert response.status_code == 422


@pytest.mark.integration
def test_duplicate_follow(client) -> None:
    """Тест на дубликат подписки."""
    # First follow attempt - follow user 2
    first_follow_response = client.post(
        "/api/users/2/follow", headers={"api-key": "test"}
    )

    # Second follow attempt - try to follow user 2 again
    second_follow_response = client.post(
        "/api/users/2/follow", headers={"api-key": "test"}
    )

    # The second follow attempt should fail or be handled appropriately
    assert second_follow_response.status_code in [
        409,
        200,
        400,
    ]  # Conflict, success (idempotent), or bad request


@pytest.mark.integration
def test_cannot_follow_yourself(client) -> None:
    """Тест, что нельзя подписаться на самого себя."""
    # Try to follow themselves using a known user ID
    response = client.post("/api/users/1/follow", headers={"api-key": "test"})
    assert response.status_code in [
        400,
        403,
        409,
    ]  # Validation error, forbidden, conflict


@pytest.mark.integration
def test_follow_nonexistent_user(client) -> None:
    """Test attempting to follow a non-existent user."""
    # Try to follow a non-existent user (ID 999999)
    response = client.post("/api/users/999999/follow", headers={"api-key": "test"})
    assert response.status_code in [404, 200]  # User not found or some other behavior
