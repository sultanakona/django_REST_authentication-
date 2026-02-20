from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
import random
import string


class UserManager(BaseUserManager):
    def create_user(self, member_id=None, password=None, **extra_fields):
        if not member_id:
            member_id = self.model.generate_member_id()

        user = self.model(member_id=member_id, **extra_fields)

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)
        return user

    def create_superuser(self, member_id, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(member_id=member_id, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    member_id = models.CharField(max_length=20, unique=True, blank=True)
    access_code = models.CharField(max_length=50)  # code used to register
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    club = models.CharField(max_length=100, blank=True, null=True)
    image_url = models.TextField(default="", blank=True)

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "member_id"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.member_id})"

    def save(self, *args, **kwargs):
        if not self.member_id:
            self.member_id = self.generate_member_id()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_member_id():
        # ✅ unique ensure
        while True:
            suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            member_id = f"K360-{suffix}"
            if not User.objects.filter(member_id=member_id).exists():
                return member_id


class Settings(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="settings")
    notifications_enabled = models.BooleanField(default=True)
    language = models.CharField(max_length=20, default="en")
    theme = models.CharField(max_length=20, default="light")

    def __str__(self):
        return f"Settings for {self.user.member_id}"