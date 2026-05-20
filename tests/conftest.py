import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_department(api_client):
    def _create(name, parent_id=None):
        payload = {"name": name}
        if parent_id is not None:
            payload["parent_id"] = parent_id
        response = api_client.post("/departments/", payload, format="json")
        assert response.status_code == 201, response.data
        return response.data

    return _create
