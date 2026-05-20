from django.db import models


class Employee(models.Model):
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.CASCADE,
        related_name="employees",
    )
    full_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    hired_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "employees"
        ordering = ("full_name",)
        indexes = [
            models.Index(fields=("department",), name="ix_employee_department"),
        ]

    def __str__(self):
        return self.full_name
