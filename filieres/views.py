import io
from django.http import FileResponse
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)

from .models import Filiere, CritereMatiere, Recommandation
from .serializers import FiliereSerializer, CritereMatiereSerializer, RecommandationSerializer
from tests_orientation.models import ResultatRiasec


def _score_notes_pour_filiere(eleve, filiere):
    """Moyenne pondérée des notes de l'élève dans les matières-clés de la filière, ramenée sur 100."""
    criteres = filiere.criteres.select_related('matiere')
    if not criteres:
        moyenne = eleve.moyenne_generale
        return round((float(moyenne) / 20) * 100, 1) if moyenne is not None else 0.0

    total_poids = 0.0
    total_pondere = 0.0
    for critere in criteres:
        note = eleve.notes.filter(matiere=critere.matiere).order_by('-trimestre').first()
        if note:
            total_pondere += float(note.moyenne) * float(critere.coefficient)
            total_poids += float(critere.coefficient)

    if total_poids == 0:
        moyenne = eleve.moyenne_generale
        return round((float(moyenne) / 20) * 100, 1) if moyenne is not None else 0.0

    moyenne_ponderee = total_pondere / total_poids
    return round((moyenne_ponderee / 20) * 100, 1)


def _score_riasec_pour_filiere(resultat_riasec, filiere):
    """Moyenne des scores RIASEC de l'élève sur les lettres dominantes de la filière."""
    if not resultat_riasec or not filiere.riasec_profil:
        return 50.0  # score neutre si pas de donnée
    scores = resultat_riasec.scores_dict()
    lettres = [c for c in filiere.riasec_profil.upper() if c in scores]
    if not lettres:
        return 50.0
    return round(sum(scores[c] for c in lettres) / len(lettres), 1)


def calculer_recommandations_pour_eleve(eleve):
    """Calcule et enregistre les recommandations de filières pour un élève. Retourne la liste triée."""
    resultat_riasec = ResultatRiasec.objects.filter(eleve=eleve).first()
    resultats = []

    for filiere in Filiere.objects.all():
        score_notes = _score_notes_pour_filiere(eleve, filiere)
        score_riasec = _score_riasec_pour_filiere(resultat_riasec, filiere)
        score_final = round(0.6 * score_notes + 0.4 * score_riasec, 1)
        resultats.append((filiere, score_notes, score_riasec, score_final))

    resultats.sort(key=lambda x: -x[3])

    recommandations = []
    for rang, (filiere, score_notes, score_riasec, score_final) in enumerate(resultats, start=1):
        rec, _ = Recommandation.objects.update_or_create(
            eleve=eleve, filiere=filiere,
            defaults={
                'score_notes': score_notes, 'score_riasec': score_riasec,
                'score_final': score_final, 'rang': rang,
            }
        )
        recommandations.append(rec)

    return recommandations


class FiliereViewSet(viewsets.ModelViewSet):
    queryset = Filiere.objects.all()
    serializer_class = FiliereSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['domaine']


class CritereMatiereViewSet(viewsets.ModelViewSet):
    queryset = CritereMatiere.objects.all()
    serializer_class = CritereMatiereSerializer
    permission_classes = [IsAuthenticated]


class RecommandationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Recommandation.objects.all()
    serializer_class = RecommandationSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], url_path='calculer')
    def calculer(self, request):
        """Recalcule les recommandations de filières pour l'élève connecté."""
        eleve = getattr(request.user, 'eleve', None)
        if not eleve:
            return Response({'detail': "Créez d'abord votre profil élève."}, status=400)
        if not eleve.notes.exists():
            return Response({'detail': "Ajoutez d'abord vos notes avant de calculer une recommandation."}, status=400)

        recommandations = calculer_recommandations_pour_eleve(eleve)
        top = recommandations[:10]
        return Response(RecommandationSerializer(top, many=True).data)

    @action(detail=False, methods=['get'], url_path='mes-recommandations')
    def mes_recommandations(self, request):
        eleve = getattr(request.user, 'eleve', None)
        if not eleve:
            return Response({'detail': "Aucun profil élève trouvé."}, status=404)
        qs = Recommandation.objects.filter(eleve=eleve).select_related('filiere').order_by('rang')[:10]
        return Response(RecommandationSerializer(qs, many=True).data)

    @action(detail=False, methods=['get'], url_path='rapport-pdf')
    def rapport_pdf(self, request):
        """Génère le rapport PDF d'orientation de l'élève connecté (profil, notes, RIASEC, filières)."""
        eleve = getattr(request.user, 'eleve', None)
        if not eleve:
            return Response({'detail': "Aucun profil élève trouvé."}, status=404)

        recommandations = Recommandation.objects.filter(eleve=eleve).select_related('filiere').order_by('rang')[:5]
        if not recommandations:
            return Response({'detail': "Calculez d'abord vos recommandations avant de générer le rapport."}, status=400)

        resultat_riasec = ResultatRiasec.objects.filter(eleve=eleve).first()
        notes = eleve.notes.select_related('matiere').order_by('matiere__nom')

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer, pagesize=A4,
            leftMargin=2*cm, rightMargin=2*cm, topMargin=1.8*cm, bottomMargin=1.8*cm
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('TitreRapport', parent=styles['Title'], textColor=colors.HexColor('#12633F'))
        h2_style = ParagraphStyle('H2', parent=styles['Heading2'], textColor=colors.HexColor('#146C43'), spaceBefore=14)
        normal = styles['Normal']

        story = []
        story.append(Paragraph("Rapport d'Orientation Scolaire", title_style))
        story.append(Paragraph(f"Généré le {timezone.now().strftime('%d/%m/%Y')}", normal))
        story.append(Spacer(1, 16))

        # Profil élève
        story.append(Paragraph("Profil de l'élève", h2_style))
        infos = [
            ['Nom complet', f"{eleve.prenom} {eleve.nom}"],
            ['Série du Bac', eleve.get_serie_bac_display()],
            ['Année du Bac', str(eleve.annee_bac)],
            ['Lycée', eleve.lycee or '—'],
            ['Moyenne générale', f"{eleve.moyenne_generale}/20" if eleve.moyenne_generale else '—'],
        ]
        t = Table(infos, colWidths=[5*cm, 10*cm])
        t.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#12633F')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, -1), 0.4, colors.HexColor('#DCE5DE')),
        ]))
        story.append(t)

        # Notes
        if notes:
            story.append(Paragraph("Relevé de notes", h2_style))
            data = [['Matière', 'Trimestre', 'Moyenne /20']]
            for n in notes:
                data.append([n.matiere.nom, n.get_trimestre_display(), f"{n.moyenne}"])
            t = Table(data, colWidths=[8*cm, 4*cm, 3*cm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#12633F')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#DCE5DE')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F6F9F6')]),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(t)

        # Profil RIASEC
        if resultat_riasec:
            story.append(Paragraph("Profil d'intérêts professionnels (RIASEC)", h2_style))
            story.append(Paragraph(f"Code dominant : <b>{resultat_riasec.code_dominant}</b>", normal))
            scores = resultat_riasec.scores_dict()
            labels = {
                'R': 'Réaliste', 'I': 'Investigateur', 'A': 'Artistique',
                'S': 'Social', 'E': 'Entreprenant', 'C': 'Conventionnel',
            }
            data = [['Dimension', 'Score /100']]
            for code, label in labels.items():
                data.append([label, f"{scores[code]}"])
            t = Table(data, colWidths=[8*cm, 4*cm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#146C43')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#DCE5DE')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F6F9F6')]),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(t)

        # Recommandations
        story.append(Paragraph("Filières recommandées", h2_style))
        data = [['Rang', 'Filière', 'Domaine', 'Score /100']]
        for r in recommandations:
            data.append([str(r.rang), r.filiere.nom, r.filiere.get_domaine_display(), f"{r.score_final}"])
        t = Table(data, colWidths=[1.5*cm, 6.5*cm, 5*cm, 3*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D9A441')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#34260A')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#DCE5DE')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F6F9F6')]),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ]))
        story.append(t)
        story.append(Spacer(1, 10))

        for r in recommandations:
            if r.filiere.description:
                story.append(Paragraph(f"<b>{r.filiere.nom}</b> — {r.filiere.description}", normal))
                story.append(Spacer(1, 4))

        doc.build(story)
        buffer.seek(0)
        filename = f"rapport_orientation_{eleve.nom}_{eleve.prenom}.pdf".replace(' ', '_')
        return FileResponse(buffer, as_attachment=True, filename=filename, content_type='application/pdf')
