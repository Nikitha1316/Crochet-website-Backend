
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    CustomerRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    LogoutSerializer,
)

from .permissions import IsAdminUserRole, IsCustomerUser


class CustomerRegistrationView(generics.CreateAPIView):

    serializer_class = CustomerRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response(
            {
                "message": "Customer registered successfully!",
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email,
                    "role": user.role,
                }
            },
            status=status.HTTP_201_CREATED
        )


class CustomLoginView(TokenObtainPairView):

    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]


class CustomerDashboardView(APIView):

    permission_classes = [IsCustomerUser]

    def get(self, request):
        return Response({
            "message": "Welcome to Crochet Customer Dashboard!",
            "email": request.user.email,
            "role": request.user.role,
        })


class AdminDashboardView(APIView):

    permission_classes = [IsAdminUserRole]

    def get(self, request):
        return Response({
            "message": "Welcome to Crochet Admin Dashboard!",
            "email": request.user.email,
            "role": request.user.role,
        })


class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Logged out successfully."},
            status=status.HTTP_200_OK
        )
