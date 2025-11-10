from rest_framework import viewsets, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from .models import Patient, Doctor, Service
from .serializers import PatientSerializer, DoctorSerializer, ServiceSerializer
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import AllowAny

User = get_user_model()


@api_view(["POST"])
def register(request):
    if request.user.role != "admin":
        return Response({"error": "Только админ может регистрировать"}, status=403)

    username = request.data.get("username")
    password = request.data.get("password")
    role = request.data.get("role", "user")

    if not username or not password:
        return Response({"error": "username и password обязательны"}, status=400)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Пользователь уже существует"}, status=400)

    user = User.objects.create_user(username=username, password=password, role=role)
    token, _ = Token.objects.get_or_create(user=user)

    return Response({"token": token.key}, status=201)


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["last_name", "first_name", "specialization"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [IsAuthenticated()]


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["last_name", "first_name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [IsAuthenticated()]


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["service_type", "location"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        date = self.request.query_params.get("datetime")
        doctor_id = self.request.query_params.get("doctor")
        patient_id = self.request.query_params.get("patient")

        if date:
            queryset = queryset.filter(datetime__date=date)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        return queryset


class PublicAuthToken(ObtainAuthToken):
    authentication_classes = []
    permission_classes = [AllowAny]


public_token = PublicAuthToken.as_view()
