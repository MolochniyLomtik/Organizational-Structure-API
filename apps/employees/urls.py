from django.urls import path

from .views import EmployeeCreateView

urlpatterns = [
    path("<int:department_id>/employees/", EmployeeCreateView.as_view(), name="employee-create"),
]
