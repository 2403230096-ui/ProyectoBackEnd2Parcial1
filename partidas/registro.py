from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
    throttle_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

User = get_user_model()


class RegistroThrottle(AnonRateThrottle):
    """Máximo 30 intentos de registro por hora desde la misma dirección IP (cuentan también los rechazados)."""
    scope = 'registro'
    rate = '30/hour'


class RegistroSerializer(serializers.Serializer):
    username = serializers.CharField(
        min_length=3,
        max_length=150,
        validators=[UnicodeUsernameValidator(message='Solo letras, números y los símbolos . @ + - _')],
        error_messages={
            'required': 'El usuario es obligatorio.',
            'blank': 'El usuario es obligatorio.',
            'min_length': 'El usuario debe tener al menos 3 caracteres.',
            'max_length': 'El usuario no puede pasar de 150 caracteres.',
        },
    )
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
        error_messages={
            'required': 'La contraseña es obligatoria.',
            'blank': 'La contraseña es obligatoria.',
            'max_length': 'La contraseña no puede pasar de 128 caracteres.',
        },
    )

    def validate_username(self, value):
        # Sin distinguir mayúsculas: "Mal" y "mal" cuentan como el mismo usuario
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('Ese usuario ya existe.')
        return value

    def validate(self, attrs):
        # Usa las reglas de AUTH_PASSWORD_VALIDATORS (largo mínimo, contraseñas comunes, etc.)
        try:
            validate_password(attrs['password'], user=User(username=attrs['username']))
        except DjangoValidationError as e:
            raise serializers.ValidationError({'password': list(e.messages)})
        return attrs


@api_view(['POST'])
@authentication_classes([])  # ignora un token viejo o inválido guardado en el navegador
@permission_classes([AllowAny])
@throttle_classes([RegistroThrottle])
def registro(request):
    """Crea un usuario y devuelve su token, igual que /api/login/, para entrar directo."""
    serializer = RegistroSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        user = User.objects.create_user(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password'],
        )
    except IntegrityError:  # dos registros simultáneos con el mismo usuario
        return Response({'username': ['Ese usuario ya existe.']}, status=status.HTTP_400_BAD_REQUEST)

    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key}, status=status.HTTP_201_CREATED)