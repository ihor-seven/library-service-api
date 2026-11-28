from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from users.serializers import UserSerializer


class CreateUserView(generics.CreateAPIView):
    """Register a new user with an email and a password (min. 8 characters)."""

    serializer_class = UserSerializer
    permission_classes = (AllowAny,)


class ManageUserView(generics.RetrieveUpdateAPIView):
    """Get or update the profile of the current user.

    Send only the fields you want to change (PATCH). The password is optional.
    """

    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user
