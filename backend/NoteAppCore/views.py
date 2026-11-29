from .emails_utils import (
    send_welcome_email,
    send_account_deletion_email,
    send_complaint_email,
)
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.views import TokenRefreshView

from django.contrib.auth import get_user_model
from django.conf import settings
from .serializers import RegisterSerializer, UserProfileSerializer
from .models import CustomUser
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer


User = get_user_model()


class CustomTokenRefreshView(TokenRefreshView):

    def post(self, request, *args, **kwargs):

        try:
            return super().post(
                request,
                *args,
                **kwargs
            )

        except CustomUser.DoesNotExist:

            return Response(
                {
                    "detail": "User account no longer exists.",
                    "code": "account_deleted",
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
            
            
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():

            user = serializer.save()

            try:
                send_welcome_email(
                    to_email=user.email,
                    username=user.username
                )

            except Exception as e:
                print("WELCOME EMAIL ERROR:", repr(e))

            return Response(
                {"message": "Account created"},
                status=201
            )

        return Response(serializer.errors, status=400)
    
    
    


class UserView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserProfileSerializer(request.user)

        return Response(serializer.data)

    def patch(self, request):

        current_password = request.data.get("current_password")

        if not current_password:
            return Response(
                {"detail": "Current password is required."},
                status=400
            )

        if not request.user.check_password(current_password):
            return Response(
                {"detail": "Current password is incorrect."},
                status=400
            )

        allowed_fields = [
            "username",
            "email",
            "phone",
            "address",
        ]

        update_fields = {}

        for field in allowed_fields:
            if field in request.data:
                update_fields[field] = request.data[field]

        if not update_fields:
            return Response(
                {"detail": "No profile changes were provided."},
                status=400
            )

        if "email" in update_fields:

            email = update_fields["email"].strip()

            if not email:
                return Response(
                    {"detail": "Email cannot be empty."},
                    status=400
                )

            if User.objects.filter(
                email__iexact=email
            ).exclude(
                pk=request.user.pk
            ).exists():

                return Response(
                    {"detail": "This email is already in use."},
                    status=400
                )

            update_fields["email"] = email

        for field, value in update_fields.items():
            setattr(request.user, field, value)

        request.user.save()

        serializer = UserProfileSerializer(request.user)

        return Response(serializer.data, status=200)

    def delete(self, request):
        try:
            current_password = request.data.get("current_password")

            if not current_password:
                return Response(
                    {"detail": "Current password is required."},
                    status=400
                )

            if not request.user.check_password(current_password):
                return Response(
                    {"detail": "Current password is incorrect."},
                    status=400
                )

            user_email = request.user.email
            username = request.user.username

           
            request.user.delete()

            

            try:
                send_account_deletion_email(
                   to_email=user_email,
                   username=username
                )
                

            except Exception as e:
                print("ACCOUNT DELETION EMAIL ERROR:", repr(e))

            return Response(
                {"message": "Your SmartNotes account has been deleted."},
                status=200
            )

        except Exception as e:
            import traceback

            print("ACCOUNT DELETION FAILED:")
            traceback.print_exc()

            return Response(
            {"detail": "Account deletion failed. Please try again later."},
            status=500
            )
        
        
        
        
        
        
class ComplaintView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        subject = request.data.get("subject", "")
        message = request.data.get("message", "")

        if not isinstance(subject, str) or not subject.strip():
            return Response(
                {"detail": "Complaint subject is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(message, str) or not message.strip():
            return Response(
                {"detail": "Complaint message is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        subject = subject.strip()
        message = message.strip()

        if len(subject) > 150:
            return Response(
                {"detail": "Subject cannot exceed 150 characters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(message) > 5000:
            return Response(
                {"detail": "Message cannot exceed 5000 characters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not getattr(settings, "SUPPORT_EMAIL", None):
            return Response(
                {"detail": "Support email is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        try:
            send_complaint_email(
                user_email=request.user.email,
                username=request.user.username,
                subject=subject,
                message=message
            )

            return Response(
                {"message": "Your complaint has been submitted successfully."},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            print("COMPLAINT EMAIL ERROR:", repr(e))

            return Response(
                {"detail": "We could not submit your complaint. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )












