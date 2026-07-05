from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count

from .models import Question, ReponseEleve, ResultatRiasec
from .serializers import (
    QuestionSerializer, ReponseEleveSerializer, ReponseBulkItemSerializer, ResultatRiasecSerializer
)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='repondre')
    def repondre(self, request):
        """
        Soumission groupée des réponses de l'élève connecté.
        Body attendu : [{"question": 1, "valeur": 4}, {"question": 2, "valeur": 2}, ...]
        """
        eleve = getattr(request.user, 'eleve', None)
        if not eleve:
            return Response({'detail': "Créez d'abord votre profil élève."}, status=400)

        serializer = ReponseBulkItemSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)

        for item in serializer.validated_data:
            ReponseEleve.objects.update_or_create(
                eleve=eleve, question_id=item['question'],
                defaults={'valeur': item['valeur']}
            )

        return Response({'detail': f"{len(serializer.validated_data)} réponse(s) enregistrée(s)."}, status=201)


class ResultatRiasecViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ResultatRiasec.objects.all()
    serializer_class = ResultatRiasecSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='calculer')
    def calculer(self, request):
        """Calcule (ou recalcule) le profil RIASEC de l'élève connecté à partir de ses réponses."""
        eleve = getattr(request.user, 'eleve', None)
        if not eleve:
            return Response({'detail': "Créez d'abord votre profil élève."}, status=400)

        reponses = ReponseEleve.objects.filter(eleve=eleve).select_related('question')
        if not reponses.exists():
            return Response({'detail': "Aucune réponse enregistrée. Passez d'abord le test."}, status=400)

        totals = {c: 0 for c in 'RIASEC'}
        counts = {c: 0 for c in 'RIASEC'}
        for r in reponses:
            cat = r.question.categorie
            totals[cat] += r.valeur
            counts[cat] += 1

        scores = {}
        for cat in 'RIASEC':
            if counts[cat] > 0:
                scores[cat] = round((totals[cat] / (5 * counts[cat])) * 100, 1)
            else:
                scores[cat] = 0.0

        code_dominant = ''.join([c for c, _ in sorted(scores.items(), key=lambda x: -x[1])[:2]])

        resultat, _ = ResultatRiasec.objects.update_or_create(
            eleve=eleve,
            defaults={
                'score_r': scores['R'], 'score_i': scores['I'], 'score_a': scores['A'],
                'score_s': scores['S'], 'score_e': scores['E'], 'score_c': scores['C'],
                'code_dominant': code_dominant,
            }
        )
        return Response(ResultatRiasecSerializer(resultat).data, status=200)

    @action(detail=False, methods=['get'], url_path='mon-resultat')
    def mon_resultat(self, request):
        eleve = getattr(request.user, 'eleve', None)
        resultat = ResultatRiasec.objects.filter(eleve=eleve).first() if eleve else None
        if not resultat:
            return Response({'detail': "Aucun résultat calculé pour le moment."}, status=404)
        return Response(ResultatRiasecSerializer(resultat).data)
