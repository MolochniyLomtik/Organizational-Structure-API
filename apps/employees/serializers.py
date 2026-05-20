from rest_framework import serializers

from .models import Employee


class NonEmptyText(serializers.CharField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data).strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class EmployeeCreateSerializer(serializers.Serializer):
    full_name = NonEmptyText(max_length=200)
    position = NonEmptyText(max_length=200)
    hired_at = serializers.DateField(required=False, allow_null=True, default=None)


class EmployeeSerializer(serializers.ModelSerializer):
    department_id = serializers.IntegerField()

    class Meta:
        model = Employee
        fields = ("id", "department_id", "full_name", "position", "hired_at", "created_at")
        read_only_fields = fields
