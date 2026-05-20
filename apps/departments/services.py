import logging
from typing import Optional

from django.db import transaction

from common.exceptions import ConflictError, NotFoundError
from .models import Department

log = logging.getLogger(__name__)

MAX_TREE_DEPTH = 5


def get_department(department_id):
    try:
        return Department.objects.get(pk=department_id)
    except Department.DoesNotExist:
        raise NotFoundError(f"Department {department_id} not found.")


@transaction.atomic
def create_department(name, parent_id):
    parent = None
    if parent_id is not None:
        try:
            parent = Department.objects.get(pk=parent_id)
        except Department.DoesNotExist:
            raise NotFoundError(f"Parent department {parent_id} not found.")

    if Department.objects.filter(name=name, parent=parent).exists():
        raise ConflictError(
            "Department with this name already exists under the same parent."
        )

    dept = Department.objects.create(name=name, parent=parent)
    log.info("department created id=%s name=%s parent_id=%s", dept.id, dept.name, parent_id)
    return dept


@transaction.atomic
def update_department(department_id, name=None, parent_id=None, parent_id_provided=False):
    # parent_id_provided нужен, чтобы отличить "поле не передали"
    # от "передали null" (переместить в корень)
    dept = get_department(department_id)

    new_parent = dept.parent
    if parent_id_provided:
        if parent_id is None:
            new_parent = None
        else:
            if parent_id == dept.id:
                raise ConflictError("Department cannot be its own parent.")
            try:
                new_parent = Department.objects.get(pk=parent_id)
            except Department.DoesNotExist:
                raise NotFoundError(f"Parent department {parent_id} not found.")
            if _creates_cycle(dept, new_parent):
                raise ConflictError("Cannot move a department into its own subtree.")

    new_name = name if name is not None else dept.name

    if (new_name, new_parent) != (dept.name, dept.parent):
        conflict = (
            Department.objects.filter(name=new_name, parent=new_parent)
            .exclude(pk=dept.pk)
            .exists()
        )
        if conflict:
            raise ConflictError(
                "Department with this name already exists under the same parent."
            )

    dept.name = new_name
    dept.parent = new_parent
    dept.save(update_fields=("name", "parent"))
    log.info("department updated id=%s name=%s parent_id=%s", dept.id, dept.name, dept.parent_id)
    return dept


@transaction.atomic
def delete_department(department_id, mode, reassign_to_department_id=None):
    dept = get_department(department_id)

    if mode == "cascade":
        deleted = dept.delete()
        log.info("department deleted id=%s mode=cascade rows=%s", department_id, deleted[0])
        return

    if mode == "reassign":
        if reassign_to_department_id is None:
            raise ConflictError("reassign_to_department_id is required for mode=reassign.")
        if reassign_to_department_id == dept.id:
            raise ConflictError("Cannot reassign employees to the department being deleted.")

        try:
            target = Department.objects.get(pk=reassign_to_department_id)
        except Department.DoesNotExist:
            raise NotFoundError(
                f"Target department {reassign_to_department_id} not found."
            )

        if target.id in _descendant_ids(dept):
            raise ConflictError(
                "Cannot reassign to a department inside the deleted subtree."
            )

        # прямые дети поднимаются на уровень выше, сотрудники переезжают
        dept.children.update(parent=dept.parent)
        dept.employees.update(department=target)
        dept.delete()
        log.info(
            "department deleted id=%s mode=reassign target=%s",
            department_id,
            reassign_to_department_id,
        )
        return

    raise ConflictError(f"Unsupported delete mode: {mode}")


def build_tree(department, depth, include_employees):
    depth = min(depth, MAX_TREE_DEPTH)

    payload = {
        "id": department.id,
        "name": department.name,
        "parent_id": department.parent_id,
        "created_at": department.created_at.isoformat(),
        "children": [],
    }

    if include_employees:
        employees = department.employees.all().order_by("full_name", "created_at")
        payload["employees"] = [
            {
                "id": e.id,
                "department_id": e.department_id,
                "full_name": e.full_name,
                "position": e.position,
                "hired_at": e.hired_at.isoformat() if e.hired_at else None,
                "created_at": e.created_at.isoformat(),
            }
            for e in employees
        ]

    if depth > 0:
        for child in department.children.all().order_by("name"):
            payload["children"].append(build_tree(child, depth - 1, include_employees))

    return payload


def _creates_cycle(dept, new_parent):
    # идём вверх от нового родителя; если упёрлись в сам dept, это цикл
    node: Optional[Department] = new_parent
    while node is not None:
        if node.id == dept.id:
            return True
        node = node.parent
    return False


def _descendant_ids(dept):
    found = set()
    stack = [dept]
    while stack:
        current = stack.pop()
        for child in current.children.all().only("id", "parent_id"):
            if child.id not in found:
                found.add(child.id)
                stack.append(child)
    return found
