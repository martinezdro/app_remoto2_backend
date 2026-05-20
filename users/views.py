from django.shortcuts import render

# Create your views here.
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
import bcrypt

from .serializers import UserSerializer
from .models import User

from rest_framework_simplejwt.tokens import RefreshToken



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
def create(request):
    serializer = UserSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['POST'])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:
        return Response({"error": "Email y password don obligatorios"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email = email)

    except User.DoesNotExist:
        return Response({"error":"El email o el password no son validos"}, status=status.HTTP_401_UNAUTHORIZED)


    if bcrypt.checkpw(password.encode('utf-8'),user.password.encode('utf-8')):
        refresh_token = RefreshToken.for_user(user)
        access_token = str(refresh_token.access_token)

        user_data = {
            "user":{

                "id": user.id,
                "name": user.name,
                "lastname": user.lastname,
                "email": user.email,
                "image": user.image,
                "notification_token": user.notification_token,
            },
            'token': access_token
        }

        return Response(user_data, status=status.HTTP_200_OK)

    else:
        return Response({"error":"El email o el password no son validos"}, status=status.HTTP_401_UNAUTHORIZED)
