from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Matiere, Eleve, Note


class MatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = Matiere
        fields = ['id', 'nom', 'code']


class NoteSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    trimestre_display = serializers.CharField(source='get_trimestre_display', read_only=True)

    class Meta:
        model = Note
        fields = ['id', 'eleve', 'matiere', 'matiere_nom', 'trimestre', 'trimestre_display', 'moyenne', 'created_at']
        read_only_fields = ['eleve', 'created_at']


class EleveSerializer(serializers.ModelSerializer):
    notes = NoteSerializer(many=True, read_only=True)
    moyenne_generale = serializers.FloatField(read_only=True)
    serie_bac_display = serializers.CharField(source='get_serie_bac_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Eleve
        fields = [
            'id', 'username', 'nom', 'prenom', 'date_naissance', 'telephone', 'lycee',
            'serie_bac', 'serie_bac_display', 'annee_bac', 'centres_interet',
            'notes', 'moyenne_generale', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class EleveCreateSerializer(serializers.ModelSerializer):
    """Utilisé pour créer/mettre à jour le profil de l'élève connecté (user déduit du token)."""

    class Meta:
        model = Eleve
        fields = [
            'id', 'nom', 'prenom', 'date_naissance', 'telephone', 'lycee',
            'serie_bac', 'annee_bac', 'centres_interet',
        ]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
