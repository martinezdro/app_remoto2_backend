from rest_framework import serializers
from .models import Role
import bcrypt;

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'image', 'route']
        

    def create(self, validated_data):        
        role = Role.objects.create(**validated_data)
        return role 

