import pytest

from apps.photos.tests.api.test_photographers import (
    PHOTOGRAPHER_COMMON_CREATE_PAYLOAD,
    BasePhotographerAPITest,
)

pytestmark = pytest.mark.django_db

## ---------------------------------------------------------------------------
## Edge Case Tests
## ---------------------------------------------------------------------------


class TestEdgeCases(BasePhotographerAPITest):
    def test_no_trailing_slash(self, editor_client):
        resp = editor_client.post(
            self.endpoint.rstrip("/"),
            PHOTOGRAPHER_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 201
