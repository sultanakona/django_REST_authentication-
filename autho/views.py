from rest_framework import status, views, permissions
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegistrationSerializer, MemberSerializer
from .models import Settings

User = get_user_model()


class RegisterView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            Settings.objects.get_or_create(user=user)

            return Response(
                {
                    "statusCode": 201,
                    "success": True,
                    "message": "Registration successful",
                    "data": {
                        "member_id": user.member_id,
                        "user": MemberSerializer(user).data,
                    },
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {
                "statusCode": 400,
                "success": False,
                "message": "Validation failed",
                "data": serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        member_id = request.data.get("member_id")
        access_code = request.data.get("access_code")

        if not member_id or not access_code:
            return Response(
                {
                    "statusCode": 400,
                    "success": False,
                    "message": "Member ID and Access Code are required",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.get(member_id=member_id)

            if user.access_code != access_code:
                return Response(
                    {
                        "statusCode": 400,
                        "success": False,
                        "message": "Invalid access code",
                        "data": None,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "statusCode": 200,
                    "success": True,
                    "message": "Login success",
                    "data": {
                        "konaToken": str(refresh.access_token),
                        "mishuuuToken": str(refresh),
                        "user": MemberSerializer(user).data,
                    },
                },
                status=status.HTTP_200_OK,
            )

        except User.DoesNotExist:
            return Response(
                {
                    "statusCode": 404,
                    "success": False,
                    "message": "User not found",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )