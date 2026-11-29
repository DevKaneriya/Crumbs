from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.contrib.auth.tokens import default_token_generator
from django.db.models import Q
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken


User = get_user_model()


def _messages(field_label):
    return {
        'required': f'Please enter your {field_label}.',
        'blank': f'Please enter your {field_label}.',
        'null': f'Please enter your {field_label}.',
    }


def _check_password(password, user=None):
    """Run Django's password validators and return their messages as a DRF error."""
    try:
        validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError(list(exc.messages))
    return password


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, error_messages={
        **_messages('first name'), 'max_length': 'First name must be 150 characters or fewer.'})
    last_name = serializers.CharField(max_length=150, error_messages={
        **_messages('last name'), 'max_length': 'Last name must be 150 characters or fewer.'})
    email = serializers.EmailField(error_messages={
        **_messages('email address'), 'invalid': 'Please enter a valid email address.'})
    password = serializers.CharField(write_only=True, trim_whitespace=False, error_messages=_messages('password'))

    def validate_email(self, value):
        email = value.lower().strip()
        if User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            raise serializers.ValidationError(
                'An account with this email already exists.', code='email_exists')
        return email

    def validate_password(self, value):
        # Length / common / numeric checks run per-field, so they show alongside other field errors.
        return _check_password(value)

    def validate(self, attrs):
        # Then check the password against the user's own details (e.g. not too similar to their email).
        candidate = User(username=attrs.get('email', ''), email=attrs.get('email', ''),
                         first_name=attrs.get('first_name', ''), last_name=attrs.get('last_name', ''))
        try:
            _check_password(attrs.get('password', ''), user=candidate)
        except serializers.ValidationError as exc:
            raise serializers.ValidationError({'password': exc.detail})
        return attrs

    def create(self, validated_data):
        email = validated_data['email']
        first_name = validated_data['first_name'].strip()
        last_name = validated_data['last_name'].strip()
        password = validated_data['password']
        return User.objects.create_user(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(error_messages=_messages('email address'))
    password = serializers.CharField(write_only=True, trim_whitespace=False, error_messages=_messages('password'))

    def validate(self, attrs):
        identifier = attrs.get('email', '').strip()
        password = attrs.get('password')

        user = User.objects.filter(
            Q(username__iexact=identifier) | Q(email__iexact=identifier)
        ).first()

        # Same message for an unknown email and a wrong password, so the form
        # can't be used to discover which emails have accounts.
        invalid = 'Incorrect email or password. Please try again.'
        if user is None:
            raise AuthenticationFailed(invalid, code='invalid_credentials')
        if not user.is_active:
            raise AuthenticationFailed('This account has been deactivated. Please contact support.',
                                       code='inactive')

        authenticated_user = authenticate(
            request=self.context.get('request'),
            username=user.username,
            password=password,
        )

        if authenticated_user is None:
            raise AuthenticationFailed(invalid, code='invalid_credentials')

        refresh = RefreshToken.for_user(authenticated_user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': authenticated_user.id,
                'first_name': authenticated_user.first_name,
                'last_name': authenticated_user.last_name,
                'name': (authenticated_user.get_full_name() or authenticated_user.get_username()),
                'email': authenticated_user.email,
                'username': authenticated_user.get_username(),
                'is_staff': authenticated_user.is_staff,
            },
        }


class CookieTokenRefreshSerializer(TokenRefreshSerializer):
    pass


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(error_messages={
        **_messages('email address'), 'invalid': 'Please enter a valid email address.'})

    def validate_email(self, value):
        return value.lower().strip()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, trim_whitespace=False,
                                         error_messages=_messages('new password'))

    def validate(self, attrs):
        try:
            # Decode the UID - handle potential padding issues
            uid_str = attrs['uid']
            
            # Add padding if necessary
            missing_padding = len(uid_str) % 4
            if missing_padding:
                uid_str += '=' * (4 - missing_padding)
            
            uid = urlsafe_base64_decode(uid_str).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, UnicodeDecodeError, User.DoesNotExist):
            raise ValidationError({'uid': ['This reset link is invalid. Please request a new one.']})

        # Check the token
        if not default_token_generator.check_token(user, attrs['token']):
            raise ValidationError(
                {'token': ['This reset link has expired or was already used. Please request a new one.']})

        try:
            _check_password(attrs['new_password'], user=user)
        except serializers.ValidationError as exc:
            raise ValidationError({'new_password': exc.detail})

        attrs['user'] = user
        return attrs

    def save(self):
        user = self.validated_data['user']
        new_password = self.validated_data['new_password']
        user.set_password(new_password)
        user.save()
        return user


from .models import CartItem, WishlistItem, Address

class CartItemSerializer(serializers.ModelSerializer):
    productId = serializers.IntegerField(source='product_id')
    
    class Meta:
        model = CartItem
        fields = ['productId', 'variant', 'quantity']

class WishlistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WishlistItem
        fields = ['product']

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'first_name', 'last_name', 'address', 'apartment', 'city', 'state', 'pin_code', 'phone_no', 'is_default']
        read_only_fields = ['id']
