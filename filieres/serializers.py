from rest_framework import serializers
from .models import Filiere, CritereMatiere, Recommandation


class CritereMatiereSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)

    class Meta:
        model = CritereMatiere
        fields = ['id', 'filiere', 'matiere', 'matiere_nom', 'coefficient']


class FiliereSerializer(serializers.ModelSerializer):
    criteres = CritereMatiereSerializer(many=True, read_only=True)
    domaine_display = serializers.CharField(source='get_domaine_display', read_only=True)

    class Meta:
        model = Filiere
        fields = [
            'id', 'nom', 'code', 'domaine', 'domaine_display', 'description', 'debouches',
            'duree_annees', 'series_bac_recommandees', 'riasec_profil', 'criteres', 'created_at',
        ]


class RecommandationSerializer(serializers.ModelSerializer):
    filiere_detail = FiliereSerializer(source='filiere', read_only=True)
    eleve_nom = serializers.CharField(source='eleve.__str__', read_only=True)

    class Meta:
        model = Recommandation
        fields = [
            'id', 'eleve', 'eleve_nom', 'filiere', 'filiere_detail',
            'score_notes', 'score_riasec', 'score_final', 'rang', 'date_calcul',
        ]
