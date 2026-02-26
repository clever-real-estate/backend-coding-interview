import jwt
import pytest

pytestmark = pytest.mark.django_db


class TestTokenEndpoint:
    def test_token_obtain(self, authenticated_client, unauthenticated_client):
        # The authenticated_client fixture already creates a user and authenticates it,
        # so we can just check that the token endpoint is working.
        response = unauthenticated_client.post(
            "/api/v1/auth/token/", {"username": "testuser", "password": "testpass123"}
        )
        assert response.status_code == 200
        assert "access" in response.json()
        assert "refresh" in response.json()

        # Test that the token can be used to access a protected endpoint
        access_token = response.json()["access"]
        unauthenticated_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        protected_response = unauthenticated_client.get("/api/v1/photographers/")
        assert protected_response.status_code == 200

    def test_token_refresh(self, authenticated_client, unauthenticated_client):
        # First obtain a token
        response = unauthenticated_client.post(
            "/api/v1/auth/token/", {"username": "testuser", "password": "testpass123"}
        )
        assert response.status_code == 200
        refresh_token = response.json()["refresh"]

        # Now refresh the token
        refresh_response = unauthenticated_client.post(
            "/api/v1/auth/token/refresh/", {"refresh": refresh_token}
        )
        assert refresh_response.status_code == 200
        assert "access" in refresh_response.json()


class TestAuthEdgecases:
    # There was a funny thing with JWTs early on - they could specify "none" as the signing algorithm,
    # which would allow an attacker to forge tokens. This test ensures that this is not possible.
    def test_jwt_none_algorithm(self, authenticated_client, unauthenticated_client):
        """This simulates an attack where the attacker tries to forge a token by specifying "none" as the signing algorithm."""

        forged_token = jwt.encode(
            {"user_id": 1, "token_type": "access"}, key=None, algorithm="none"
        )
        unauthenticated_client.credentials(HTTP_AUTHORIZATION=f"Bearer {forged_token}")
        response = unauthenticated_client.get("/api/v1/photographers/")
        assert response.status_code == 401
