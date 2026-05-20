import pytest

pytestmark = pytest.mark.django_db


def test_create_employee(api_client, create_department):
    dept = create_department("Engineering")
    response = api_client.post(
        f"/departments/{dept['id']}/employees/",
        {
            "full_name": "Ada Lovelace",
            "position": "Engineer",
            "hired_at": "2024-01-15",
        },
        format="json",
    )
    assert response.status_code == 201
    assert response.data["full_name"] == "Ada Lovelace"
    assert response.data["department_id"] == dept["id"]
    assert response.data["hired_at"] == "2024-01-15"


def test_create_in_missing_department(api_client):
    response = api_client.post(
        "/departments/9999/employees/",
        {"full_name": "Nobody", "position": "Ghost"},
        format="json",
    )
    assert response.status_code == 404


def test_full_name_required(api_client, create_department):
    dept = create_department("Engineering")
    response = api_client.post(
        f"/departments/{dept['id']}/employees/",
        {"full_name": "   ", "position": "Engineer"},
        format="json",
    )
    assert response.status_code == 400


def test_position_required(api_client, create_department):
    dept = create_department("Engineering")
    response = api_client.post(
        f"/departments/{dept['id']}/employees/",
        {"full_name": "Ada", "position": ""},
        format="json",
    )
    assert response.status_code == 400
