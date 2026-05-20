import pytest

pytestmark = pytest.mark.django_db


def test_create_root(api_client):
    response = api_client.post("/departments/", {"name": "Engineering"}, format="json")
    assert response.status_code == 201
    assert response.data["name"] == "Engineering"
    assert response.data["parent_id"] is None


def test_name_is_trimmed(api_client):
    response = api_client.post("/departments/", {"name": "   Sales   "}, format="json")
    assert response.status_code == 201
    assert response.data["name"] == "Sales"


def test_blank_name_rejected(api_client):
    response = api_client.post("/departments/", {"name": "   "}, format="json")
    assert response.status_code == 400


def test_missing_parent_returns_404(api_client):
    response = api_client.post(
        "/departments/", {"name": "Sub", "parent_id": 9999}, format="json"
    )
    assert response.status_code == 404


def test_sibling_name_must_be_unique(api_client, create_department):
    parent = create_department("Engineering")
    create_department("Backend", parent_id=parent["id"])
    response = api_client.post(
        "/departments/",
        {"name": "Backend", "parent_id": parent["id"]},
        format="json",
    )
    assert response.status_code == 409


def test_root_name_must_be_unique(api_client, create_department):
    create_department("Engineering")
    response = api_client.post("/departments/", {"name": "Engineering"}, format="json")
    assert response.status_code == 409


def test_tree_depth(api_client, create_department):
    root = create_department("Root")
    child = create_department("Child", parent_id=root["id"])
    grandchild = create_department("Grandchild", parent_id=child["id"])

    r1 = api_client.get(f"/departments/{root['id']}?depth=1")
    assert r1.status_code == 200
    assert len(r1.data["children"]) == 1
    assert r1.data["children"][0]["id"] == child["id"]
    assert r1.data["children"][0]["children"] == []

    r2 = api_client.get(f"/departments/{root['id']}?depth=2")
    assert r2.data["children"][0]["children"][0]["id"] == grandchild["id"]


def test_include_employees_toggle(api_client, create_department):
    dept = create_department("Engineering")
    api_client.post(
        f"/departments/{dept['id']}/employees/",
        {"full_name": "Ada Lovelace", "position": "Engineer"},
        format="json",
    )

    with_emp = api_client.get(f"/departments/{dept['id']}")
    assert len(with_emp.data["employees"]) == 1

    without = api_client.get(f"/departments/{dept['id']}?include_employees=false")
    assert "employees" not in without.data


def test_rename(api_client, create_department):
    dept = create_department("Engineering")
    response = api_client.patch(
        f"/departments/{dept['id']}", {"name": "R&D"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["name"] == "R&D"


def test_move_under_new_parent(api_client, create_department):
    a = create_department("A")
    b = create_department("B")
    response = api_client.patch(
        f"/departments/{b['id']}", {"parent_id": a["id"]}, format="json"
    )
    assert response.status_code == 200
    assert response.data["parent_id"] == a["id"]


def test_self_parent_rejected(api_client, create_department):
    dept = create_department("Solo")
    response = api_client.patch(
        f"/departments/{dept['id']}", {"parent_id": dept["id"]}, format="json"
    )
    assert response.status_code == 409


def test_cycle_rejected(api_client, create_department):
    root = create_department("Root")
    child = create_department("Child", parent_id=root["id"])
    response = api_client.patch(
        f"/departments/{root['id']}", {"parent_id": child["id"]}, format="json"
    )
    assert response.status_code == 409


def test_delete_cascade(api_client, create_department):
    root = create_department("Root")
    child = create_department("Child", parent_id=root["id"])
    api_client.post(
        f"/departments/{child['id']}/employees/",
        {"full_name": "X", "position": "Y"},
        format="json",
    )
    response = api_client.delete(f"/departments/{root['id']}?mode=cascade")
    assert response.status_code == 204
    assert api_client.get(f"/departments/{root['id']}").status_code == 404
    assert api_client.get(f"/departments/{child['id']}").status_code == 404


def test_delete_reassign(api_client, create_department):
    root = create_department("Root")
    middle = create_department("Middle", parent_id=root["id"])
    leaf = create_department("Leaf", parent_id=middle["id"])
    target = create_department("Target")

    api_client.post(
        f"/departments/{middle['id']}/employees/",
        {"full_name": "Mover", "position": "QA"},
        format="json",
    )

    response = api_client.delete(
        f"/departments/{middle['id']}?mode=reassign&reassign_to_department_id={target['id']}"
    )
    assert response.status_code == 204

    assert api_client.get(f"/departments/{middle['id']}").status_code == 404
    root_tree = api_client.get(f"/departments/{root['id']}?depth=2").data
    assert leaf["id"] in [c["id"] for c in root_tree["children"]]

    target_tree = api_client.get(f"/departments/{target['id']}").data
    assert "Mover" in [e["full_name"] for e in target_tree["employees"]]


def test_reassign_requires_target(api_client, create_department):
    dept = create_department("Solo")
    response = api_client.delete(f"/departments/{dept['id']}?mode=reassign")
    assert response.status_code == 400
