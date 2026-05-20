from rest_framework import serializers

from .models import Department


class NonEmptyName(serializers.CharField):
    # триммит пробелы по краям и не разрешает пустую строку
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class DepartmentCreateSerializer(serializers.Serializer):
    name = NonEmptyName(max_length=200)
    parent_id = serializers.IntegerField(required=False, allow_null=True, default=None)


class DepartmentPatchSerializer(serializers.Serializer):
    name = NonEmptyName(max_length=200, required=False)
    parent_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs


class DepartmentSerializer(serializers.ModelSerializer):
    parent_id = serializers.IntegerField(allow_null=True)

    class Meta:
        model = Department
        fields = ("id", "name", "parent_id", "created_at")
        read_only_fields = fields


class DepartmentDeleteQuerySerializer(serializers.Serializer):
    mode = serializers.ChoiceField(choices=("cascade", "reassign"))
    reassign_to_department_id = serializers.IntegerField(required=False)

    def validate(self, attrs):
        if attrs["mode"] == "reassign" and not attrs.get("reassign_to_department_id"):
            raise serializers.ValidationError(
                {"reassign_to_department_id": "Required when mode=reassign."}
            )
        return attrs


class DepartmentTreeQuerySerializer(serializers.Serializer):
    depth = serializers.IntegerField(required=False, default=1, min_value=0, max_value=5)
    include_employees = serializers.BooleanField(required=False, default=True)
