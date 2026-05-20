from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=200)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "departments"
        ordering = ("name",)
        constraints = [
            # имя уникально в пределах одного parent; для NULL parent нужен
            # отдельный частичный индекс, иначе postgres его не зачтёт
            models.UniqueConstraint(
                fields=("name", "parent"),
                name="uq_department_name_parent",
                condition=models.Q(parent__isnull=False),
            ),
            models.UniqueConstraint(
                fields=("name",),
                name="uq_department_name_root",
                condition=models.Q(parent__isnull=True),
            ),
        ]
        indexes = [
            models.Index(fields=("parent",), name="ix_department_parent"),
        ]

    def __str__(self):
        return self.name
