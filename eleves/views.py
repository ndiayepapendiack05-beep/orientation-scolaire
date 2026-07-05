from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import Matiere, Eleve, Note
from .serializers import MatiereSerializer, EleveSerializer, EleveCreateSerializer, NoteSerializer


class MatiereViewSet(viewsets.ModelViewSet):
    queryset = Matiere.objects.all()
    serializer_class = MatiereSerializer
    permission_classes = [IsAuthenticated]


class EleveViewSet(viewsets.ModelViewSet):
    queryset = Eleve.objects.all()
    serializer_class = EleveSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['serie_bac', 'annee_bac']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return EleveCreateSerializer
        return EleveSerializer

    @action(detail=False, methods=['get', 'put', 'patch'], url_path='mon-profil')
    def mon_profil(self, request):
        """Récupère ou met à jour le profil élève de l'utilisateur connecté."""
        eleve = getattr(request.user, 'eleve', None)

        if request.method == 'GET':
            if not eleve:
                return Response({'detail': "Aucun profil élève trouvé pour ce compte."}, status=404)
            return Response(EleveSerializer(eleve).data)

        # PUT / PATCH : créer ou mettre à jour
        serializer = EleveCreateSerializer(eleve, data=request.data, partial=(request.method == 'PATCH'))
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(EleveSerializer(serializer.instance).data, status=200 if eleve else 201)


class NoteViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['eleve', 'matiere', 'trimestre']

    def get_queryset(self):
        qs = super().get_queryset()
        eleve_id = self.request.query_params.get('eleve')
        if eleve_id:
            qs = qs.filter(eleve_id=eleve_id)
        return qs

    def perform_create(self, serializer):
        eleve_id = self.request.data.get('eleve')
        if eleve_id:
            serializer.save(eleve_id=eleve_id)
        else:
            serializer.save(eleve=self.request.user.eleve)


from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer


class RegisterView(APIView):
    """Inscription publique d'un nouvel élève (crée le compte utilisateur)."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'Compte créé avec succès. Vous pouvez maintenant vous connecter.'}, status=status.HTTP_201_CREATED)
