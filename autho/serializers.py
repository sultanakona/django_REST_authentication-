from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Settings

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["access_code", "full_name", "phone_number", "dob", "position", "club"]
        extra_kwargs = {
            "access_code": {"required": True},
            "full_name": {"required": True},
        }

    def validate_access_code(self, value):
        if not value:
            raise serializers.ValidationError("Access code is required.")
        return value

    def create(self, validated_data):
        # member_id auto-generate inside manager/model
        user = User.objects.create_user(**validated_data)
        return user


class SettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settings
        fields = ["notifications_enabled", "language", "theme"]


class MemberSerializer(serializers.ModelSerializer):
    settings = SettingsSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "member_id",
            "full_name",
            "phone_number",
            "dob",
            "position",
            "club",
            "image_url",
            "date_joined",
            "settings",
        ]
        read_only_fields = ["member_id", "date_joined", "settings"]