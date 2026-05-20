# Create your views here.
from django.shortcuts import render
from django.shortcuts import get_object_or_404

# Create your views here.
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from rest_framework import status
import bcrypt

from users.serializers import UserSerializer
from users.models import User, UserHasRoles


from authentication.serializers import RoleSerializer
from authentication.models import Role

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny

from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings



# GET -> OBTENER
# POST -> CREAR
# PUT -> ACTUALIZAR
# DELETE -> BORRAR

# 200 rpta exitosa
# 400 o 500 Error


@api_view(['GET'])
def test_api(request):

    return Response({
        'message': 'Django rest_framework funcionando correctamente'
    })



@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):

    try:

        serializer = UserSerializer(data=request.data)

        if serializer.is_valid():

            user = serializer.save()

            client_role = get_object_or_404(
                Role,
                name='cliente'
            )

            UserHasRoles.objects.create(
                user=user,
                role=client_role
            )

            refresh_token = getCustomTokenForUser(user)
            access_token = str(refresh_token.access_token)

            roles = Role.objects.filter(userhasroles__user=user)
            roles_serializer = RoleSerializer(roles, many=True)

            response_data = {

                "user": {

                    "id": user.id,
                    "name": user.name,
                    "lastname": user.lastname,
                    "email": user.email,
                    "phone": user.phone,

                    "image": (
                        f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                        if user.image else None
                    ),

                    "notification_token": user.notification_token,

                    "roles": roles_serializer.data,

                },

                "token": "Bearer " + access_token

            }

            return Response(
                response_data,
                status=status.HTTP_201_CREATED
            )

        error_messages = []

        for field, errors in serializer.errors.items():
            for error in errors:
                error_messages.append(f"{field}: {error}")

        return Response(
            {
                "message": error_messages,
                "statusCode": status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception as e:

        return Response(
            {
                "message": str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )





@api_view(['POST'])
@permission_classes([AllowAny])
def registerRole(request):
    serializer = RoleSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




def get_custom_token_for_user(user):
    refresh_token = RefreshToken.for_user(user)
    # agregar datos adicionales al payload del token

    refresh_token.payload['id'] = user.id 
    refresh_token.payload['name'] = user.name 
    return refresh_token


def getCustomTokenForUser(user):
    refresh_token = RefreshToken.for_user(user)
    del refresh_token.payload['user_id']
    refresh_token.payload['id'] = user.id
    refresh_token.payload['name'] = user.name
    return refresh_token



@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):

    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:

        return Response(
            {
                "message": "Email y password son obligatorios",
                "statusCode": status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    try:

        user = User.objects.get(email=email)

    except User.DoesNotExist:

        return Response(
            {
                "message": "El email o el password no son validos",
                "statusCode": status.HTTP_401_UNAUTHORIZED
            },
            status=status.HTTP_401_UNAUTHORIZED
        )

    if bcrypt.checkpw(
        password.encode('utf-8'),
        user.password.encode('utf-8')
    ):

        refresh_token = getCustomTokenForUser(user)
        access_token = str(refresh_token.access_token)

        roles = Role.objects.filter(userhasroles__user=user)
        roles_serializer = RoleSerializer(roles, many=True)

        user_data = {

            "user": {

                "id": user.id,
                "name": user.name,
                "lastname": user.lastname,
                "email": user.email,
                "phone": user.phone,

                "image": (
                    f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                    if user.image else None
                ),

                "notification_token": user.notification_token,

                "roles": roles_serializer.data,

            },

            "token": "Bearer " + access_token

        }

        return Response(
            user_data,
            status=status.HTTP_200_OK
        )

    else:

        return Response(
            {
                "message": "El email o el password no son validos",
                "statusCode": status.HTTP_401_UNAUTHORIZED
            },
            status=status.HTTP_401_UNAUTHORIZED
        )




@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update(request, user):

    if str(request.user.id) != str(user):

        return Response(
            {
                "message": "No tienes permiso para actualizar este usuario",
                "statusCode": status.HTTP_403_FORBIDDEN
            },
            status=status.HTTP_403_FORBIDDEN
        )

    try:

        user = User.objects.get(id=user)

    except User.DoesNotExist:

        return Response(
            {
                "message": "El usuario no existe",
                "statusCode": status.HTTP_404_NOT_FOUND
            },
            status=status.HTTP_404_NOT_FOUND
        )

    name = request.data.get('name')
    lastname = request.data.get('lastname')
    phone = request.data.get('phone')

    if name is None and lastname is None and phone is None:

        return Response(
            {
                "message": "No se enviaron datos para actualizar",
                "statusCode": status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    if name is not None:
        user.name = name

    if lastname is not None:
        user.lastname = lastname

    if phone is not None:
        user.phone = phone

    user.save()

    roles = Role.objects.filter(userhasroles__user=user)
    roles_serializer = RoleSerializer(roles, many=True)

    user_data = {

        "user": {

            "id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "phone": user.phone,

            "image": (
                f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                if user.image else None
            ),

            "notification_token": user.notification_token,

            "roles": roles_serializer.data,

        }

    }

    return Response(
        user_data,
        status=status.HTTP_200_OK
    )



@api_view(['PUT', 'POST'])
@permission_classes([IsAuthenticated])
def updateWithImage(request, user):

    if str(request.user.id) != str(user):

        return Response(
            {
                "message": "No tienes permiso para actualizar este usuario",
                "statusCode": status.HTTP_403_FORBIDDEN
            },
            status=status.HTTP_403_FORBIDDEN
        )

    try:

        user = User.objects.get(id=user)

    except User.DoesNotExist:

        return Response(
            {
                "message": "El usuario no existe",
                "statusCode": status.HTTP_404_NOT_FOUND
            },
            status=status.HTTP_404_NOT_FOUND
        )

    name = request.data.get('name')
    lastname = request.data.get('lastname')
    phone = request.data.get('phone')

    image = request.FILES.get('image')

    if (
        name is None and
        lastname is None and
        phone is None and
        image is None
    ):

        return Response(
            {
                "message": "No se enviaron datos para actualizar",
                "statusCode": status.HTTP_400_BAD_REQUEST
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    if name is not None:
        user.name = name

    if lastname is not None:
        user.lastname = lastname

    if phone is not None:
        user.phone = phone

    if image is not None:

        file_path = f'uploads/users/{user.id}/{image.name}'

        saved_path = default_storage.save(
            file_path,
            ContentFile(image.read())
        )

        user.image = default_storage.url(saved_path)

    user.save()

    roles = Role.objects.filter(userhasroles__user=user)
    roles_serializer = RoleSerializer(roles, many=True)

    user_data = {

        "user": {

            "id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "phone": user.phone,

            "image": (
                f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                if user.image else None
            ),

            "notification_token": user.notification_token,

            "roles": roles_serializer.data,

        }

    }

    return Response(
        user_data,
        status=status.HTTP_200_OK
    )



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_by_id(request, user):

    try:

        user = User.objects.get(id=user)

    except User.DoesNotExist:

        return Response(
            {
                "message": "El usuario no existe",
                "statusCode": status.HTTP_404_NOT_FOUND
            },
            status=status.HTTP_404_NOT_FOUND
        )

    roles = Role.objects.filter(userhasroles__user=user)
    roles_serializer = RoleSerializer(roles, many=True)

    user_data = {

        "user": {

            "id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "phone": user.phone,

            "image": (
                f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                if user.image else None
            ),

            "notification_token": user.notification_token,

            "roles": roles_serializer.data,

        }

    }

    return Response(
        user_data,
        status=status.HTTP_200_OK
    )




@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_users(request):

    users = User.objects.all()

    users_data = []

    for user in users:

        roles = Role.objects.filter(userhasroles__user=user)
        roles_serializer = RoleSerializer(roles, many=True)

        user_data = {

            "id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "phone": user.phone,

            "image": (
                f'http://{settings.GLOBAL_IP}:{settings.GLOBAL_HOST}{user.image}'
                if user.image else None
            ),

            "notification_token": user.notification_token,

            "roles": roles_serializer.data,

        }

        users_data.append(user_data)

    return Response(
        {
            "users": users_data
        },
        status=status.HTTP_200_OK
    )