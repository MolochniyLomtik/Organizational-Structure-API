from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import (
    DepartmentCreateSerializer,
    DepartmentDeleteQuerySerializer,
    DepartmentPatchSerializer,
    DepartmentSerializer,
    DepartmentTreeQuerySerializer,
)


class DepartmentListCreateView(APIView):
    def post(self, request):
        serializer = DepartmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        dept = services.create_department(
            name=data["name"],
            parent_id=data.get("parent_id"),
        )
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_201_CREATED)


class DepartmentDetailView(APIView):
    def get(self, request, department_id):
        query = DepartmentTreeQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        dept = services.get_department(department_id)
        tree = services.build_tree(
            dept,
            depth=query.validated_data["depth"],
            include_employees=query.validated_data["include_employees"],
        )
        return Response(tree)

    def patch(self, request, department_id):
        serializer = DepartmentPatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        dept = services.update_department(
            department_id,
            name=data.get("name"),
            parent_id=data.get("parent_id"),
            parent_id_provided="parent_id" in data,
        )
        return Response(DepartmentSerializer(dept).data)

    def delete(self, request, department_id):
        query = DepartmentDeleteQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        services.delete_department(
            department_id,
            mode=query.validated_data["mode"],
            reassign_to_department_id=query.validated_data.get("reassign_to_department_id"),
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
