from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for registering a new user (customer or seller)."""
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'user_type']

    def validate_user_type(self, value):
        if value not in ('customer', 'seller'):
            raise serializers.ValidationError(
                "user_type must be 'customer' or 'seller'."
            )
        return value

    def create(self, validated_data):
        """Create a new user with a hashed password."""
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            user_type=validated_data['user_type'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for authenticating a user and returning a token."""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials. Please try again.')
        if not user.is_active:
            raise serializers.ValidationError('This account has been deactivated.')
        data['user'] = user
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    """Read-only serializer for returning user profile info."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'user_type', 'date_joined']
        read_only_fields = fields