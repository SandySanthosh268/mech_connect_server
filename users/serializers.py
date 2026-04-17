from rest_framework import serializers
from django.contrib.auth import get_user_model
from api.models import MechanicProfile

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=['ROLE_CUSTOMER', 'ROLE_MECHANIC', 'ROLE_ADMIN'])
    name = serializers.CharField(required=False, allow_blank=True, default='')
    phone = serializers.CharField(required=False, allow_blank=True, default='')
    address = serializers.CharField(required=False, allow_blank=True, default='')
    workshopName = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        email = validated_data['email']
        password = validated_data['password']
        role = validated_data['role']
        name = validated_data.get('name', '')
        phone = validated_data.get('phone', '')
        address = validated_data.get('address', '')

        parts = name.split(' ', 1) if name else ['']
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''

        user = User(
            username=email,  
            email=email,
            role=role,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone,
            address=address,
        )
        user.set_password(password)
        user.save()

        if role == 'ROLE_MECHANIC':
            workshop = validated_data.get('workshopName', '')
            MechanicProfile.objects.create(
                user=user,
                workshop_name=workshop,
                location=address,
            )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    mechanicId = serializers.SerializerMethodField()
    workshopName = serializers.SerializerMethodField()
    phone = serializers.CharField(source='phone_number', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'name', 'first_name', 'last_name',
                  'phone_number', 'phone', 'address', 'mechanicId', 'workshopName')
        read_only_fields = ('id', 'username', 'role')

    def get_name(self, obj):
        return obj.name

    def get_mechanicId(self, obj):
        if hasattr(obj, 'mechanic_profile'):
            return obj.mechanic_profile.id
        return None

    def get_workshopName(self, obj):
        if hasattr(obj, 'mechanic_profile'):
            return obj.mechanic_profile.workshop_name or ''
        return None


class CustomerProfileSerializer(serializers.ModelSerializer):
    name = serializers.CharField(required=False)
    phone = serializers.CharField(source='phone_number', required=False)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'name', 'first_name', 'last_name',
                  'phone_number', 'phone', 'address')
        read_only_fields = ('id', 'username')

    def update(self, instance, validated_data):
        name = validated_data.pop('name', None)
        if name:
            parts = name.split(' ', 1)
            instance.first_name = parts[0]
            instance.last_name = parts[1] if len(parts) > 1 else ''
        return super().update(instance, validated_data)
