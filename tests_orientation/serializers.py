from rest_framework import serializers
from .models import Question, ReponseEleve, ResultatRiasec


class QuestionSerializer(serializers.ModelSerializer):
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'enonce', 'categorie', 'categorie_display', 'ordre']


class ReponseEleveSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReponseEleve
        fields = ['id', 'eleve', 'question', 'valeur', 'created_at']
        read_only_fields = ['eleve', 'created_at']


class ReponseBulkItemSerializer(serializers.Serializer):
    question = serializers.IntegerField()
    valeur = serializers.IntegerField(min_value=1, max_value=5)


class ResultatRiasecSerializer(serializers.ModelSerializer):
    scores = serializers.SerializerMethodField()

    class Meta:
        model = ResultatRiasec
        fields = ['id', 'eleve', 'scores', 'code_dominant', 'date_calcul']

    def get_scores(self, obj):
        return obj.scores_dict()
