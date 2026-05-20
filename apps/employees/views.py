from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import EmployeeCreateSerializer, EmployeeSerializer


class EmployeeCreateView(APIView):
    def post(self, request, department_id):
        serializer = EmployeeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        employee = services.create_employee(
            department_id=department_id,
            full_name=data["full_name"],
            position=data["position"],
            hired_at=data.get("hired_at"),
        )
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)
