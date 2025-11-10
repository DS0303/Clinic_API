from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import PatientViewSet, DoctorViewSet, ServiceViewSet, register
from .views import public_token

router = DefaultRouter()
router.register(r"patients", PatientViewSet)
router.register(r"doctors", DoctorViewSet)
router.register(r"services", ServiceViewSet)

urlpatterns = [
    path("register/", register, name="register"),
    path("token/", obtain_auth_token, name="token"),
    path("token/", public_token, name="token"),
]

urlpatterns += router.urls
