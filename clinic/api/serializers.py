from rest_framework import serializers
from django.utils import timezone
from datetime import date
from .models import Patient, Doctor, Service


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Patient
        fields = "__all__"
        read_only_fields = ("id",)
        extra_kwargs = {
            "passport": {"write_only": True},
        }

    def get_full_name(self, obj):
        return f"{obj.last_name} {obj.first_name} {(obj.middle_name or '').strip()}".strip()

    def validate_first_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError("Имя должно содержать только буквы.")
        return value

    def validate_last_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError("Фамилия должна содержать только буквы.")
        return value

    def validate_middle_name(self, value):
        if value and not value.replace("-", "").isalpha():
            raise serializers.ValidationError("Отчество должно содержать только буквы.")
        return value

    def validate_birth_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Дата рождения не может быть в будущем.")
        return value

    def validate_phone(self, value):
        import re

        if value and not re.match(r"^\+?\d{10,15}$", value):
            raise serializers.ValidationError(
                "Телефон должен быть в формате +79991234567."
            )
        return value

    def validate_passport(self, value):
        import re

        if not re.match(r"^[\dA-Za-z\s-]+$", value):
            raise serializers.ValidationError("Недопустимые символы в паспорте.")
        return value


class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Doctor
        fields = "__all__"
        read_only_fields = ("id",)

    def get_full_name(self, obj):
        return f"{obj.last_name} {obj.first_name} {(obj.middle_name or '').strip()}".strip()

    def validate_first_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError("Имя должно содержать только буквы.")
        return value

    def validate_last_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError("Фамилия должна содержать только буквы.")
        return value

    def validate_birth_date(self, value):
        age = (date.today() - value).days // 365
        if age < 18:
            raise serializers.ValidationError(
                "Возраст врача должен быть не менее 18 лет."
            )
        return value

    def validate_specialization(self, value):
        if len(value) < 3:
            raise serializers.ValidationError(
                "Название специализации слишком короткое."
            )
        return value


class ServiceSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(queryset=Doctor.objects.all())
    patient = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.all())
    doctor_detail = DoctorSerializer(source="doctor", read_only=True)
    patient_detail = PatientSerializer(source="patient", read_only=True)

    class Meta:
        model = Service
        fields = (
            "id",
            "service_type",
            "cost",
            "datetime",
            "location",
            "doctor",
            "patient",
            "doctor_detail",
            "patient_detail",
        )
        read_only_fields = ("id", "doctor_detail", "patient_detail")

    def validate_service_type(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "Название услуги должно быть длиннее 3 символов."
            )
        return value

    def validate_cost(self, value):
        if value < 0:
            raise serializers.ValidationError("Стоимость не может быть отрицательной.")
        return value

    def validate_datetime(self, value):
        if value < timezone.now():
            raise serializers.ValidationError(
                "Дата и время услуги должны быть в будущем."
            )
        return value
