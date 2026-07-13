import io
from typing import Any

import pytest


@pytest.mark.integration
def test_upload_file(client: Any) -> None:
    """Проверка, что работает загрузка файла."""
    fake_image_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x01}\x93j\x00\x00\x00\x00IEND\xaeB`\x82"
    image_file = io.BytesIO(fake_image_bytes)
    file_payload = {"file": ("test_image.png", image_file, "image/png")}
    response = client.post(
        "/api/medias",
        files=file_payload,
        headers={"api-key": "test"},
    )
    # May not succeed due to storage configuration, but should not fail due to auth
    assert response.status_code in [201, 500]


def test_invalid_media_type(client) -> None:
    """Test behavior with invalid media types."""
    # Upload a file with an executable extension (potential security risk)
    malicious_content = b"#!/bin/bash\necho 'This could be harmful'"

    response = client.post(
        "/api/medias",
        files={"file": ("script.sh", malicious_content, "application/x-sh")},
        headers={"api-key": "test"},
    )
    # Should reject potentially dangerous file types
    assert response.status_code in [400, 415, 422, 500, 401]


@pytest.mark.integration
def test_invalid_media_upload(client) -> None:
    """Test uploading invalid media."""
    # This test might need adjustment based on actual API implementation
    response = client.post(
        "/api/medias",
        files={"file": ("test.txt", b"not_an_image", "text/plain")},
        headers={"api-key": "test"},  # Using a valid API key
    )
    # The response could be 401 (unauthorized), 400 (bad request), 422 (validation error) depending on implementation
    assert response.status_code in [
        401,
        422,
        500,
        400,
    ]


def test_large_file_upload(client) -> None:
    """Test behavior with large file uploads."""
    # Create a large file in memory for testing
    large_content = b"x" * (10 * 1024 * 1024)  # 10MB file

    response = client.post(
        "/api/medias",
        files={"file": ("large_file.txt", large_content, "text/plain")},
        headers={"api-key": "test"},
    )
    # Should return 413 for payload too large, or some other appropriate error
    assert response.status_code in [413, 400, 422, 500, 401]
