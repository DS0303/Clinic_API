from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from datetime import date


class User(AbstractUser):
    ROLE_CHOICES = [
        ("user", "User"),
        ("admin", "Admin"),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="user")

    def __str__(self):
        return f"{self.username} ({self.role})"


class Patient(models.Model):
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    GENDER_CHOICES = (("М", "Мужской"), ("Ж", "Женский"))
    gender = models.CharField(
        max_length=1, choices=GENDER_CHOICES, blank=True, null=True
    )
    birth_date = models.DateField()
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        validators=[
            RegexValidator(
                regex=r"^\+?\d{10,15}$", message="Некорректный формат телефона."
            )
        ],
    )
    address = models.TextField(blank=True, null=True)
    passport_validator = RegexValidator(
        regex=r"^[\dA-Za-z\s-]+$", message="Недопустимые символы в паспорте."
    )
    passport = models.CharField(
        max_length=20, unique=True, validators=[passport_validator]
    )

    def clean(self):
        if self.birth_date > date.today():
            raise ValidationError(
                {"birth_date": "Дата рождения не может быть в будущем."}
            )

    def __str__(self):
        return f"{self.last_name} {self.first_name} {(self.middle_name or '').strip()}".strip()

    class Meta:
        ordering = ["last_name", "first_name"]


class Doctor(models.Model):
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    birth_date = models.DateField()
    specialization = models.CharField(max_length=200)

    def clean(self):
        age = (date.today() - self.birth_date).days / 365
        if age < 18:
            raise ValidationError(
                {"birth_date": "Возраст врача должен быть не менее 18 лет."}
            )

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.specialization})"

    class Meta:
        ordering = ["last_name", "first_name"]


class Service(models.Model):
    service_type = models.CharField(max_length=200)
    cost = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    datetime = models.DateTimeField()
    location = models.CharField(max_length=200, blank=True, null=True)
    doctor = models.ForeignKey(
        Doctor, on_delete=models.PROTECT, related_name="services"
    )
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="services"
    )

    def clean(self):
        if self.datetime.date() < date.today():
            raise ValidationError(
                {"datetime": "Нельзя назначить услугу на прошедшую дату."}
            )

    def __str__(self):
        dt = self.datetime.isoformat() if self.datetime else ""
        return f"{self.patient} - {self.doctor}, {self.service_type} на {dt}"

    class Meta:
        ordering = ["-datetime"]
