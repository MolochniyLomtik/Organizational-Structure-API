import logging

from django.db import transaction

from apps.departments.services import get_department
from .models import Employee

log = logging.getLogger(__name__)


@transaction.atomic
def create_employee(department_id, full_name, position, hired_at):
    department = get_department(department_id)
    employee = Employee.objects.create(
        department=department,
        full_name=full_name,
        position=position,
        hired_at=hired_at,
    )
    log.info("employee created id=%s department_id=%s", employee.id, department_id)
    return employee
