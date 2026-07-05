from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from eleves.models import Eleve, Matiere


class Filiere(models.Model):
    """Filière universitaire proposée en recommandation."""

    DOMAINE_CHOICES = [
        ('sciences', 'Sciences & Ingénierie'),
        ('sante', 'Santé'),
        ('droit_sp', 'Droit & Sciences Politiques'),
        ('eco_gestion', 'Économie & Gestion'),
        ('lettres_shs', 'Lettres & Sciences Humaines'),
        ('info_tech', 'Informatique & Technologies'),
        ('arts', 'Arts & Design'),
    ]

    nom = models.CharField(max_length=150)
    code = models.CharField(max_length=15, unique=True)
    domaine = models.CharField(max_length=20, choices=DOMAINE_CHOICES)
    description = models.TextField(blank=True)
    debouches = models.TextField(blank=True, help_text="Métiers / débouchés typiques")
    duree_annees = models.PositiveSmallIntegerField(default=3)
    series_bac_recommandees = models.CharField(
        max_length=50, blank=True,
        help_text="Codes séries séparés par des virgules, ex : 'S1,S2'"
    )
    riasec_profil = models.CharField(
        max_length=6, blank=True,
        help_text="2-3 lettres RIASEC dominantes de la filière, ex : 'IR'"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nom']
        verbose_name = "Filière"
        verbose_name_plural = "Filières"

    def __str__(self):
        return f"{self.nom} ({self.code})"

    def series_list(self):
        return [s.strip() for s in self.series_bac_recommandees.split(',') if s.strip()]


class CritereMatiere(models.Model):
    """Poids d'une matière dans le calcul du score 'notes' d'une filière."""

    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='criteres')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='criteres_filieres')
    coefficient = models.DecimalField(
        max_digits=3, decimal_places=1, default=1.0,
        validators=[MinValueValidator(0.5), MaxValueValidator(5.0)]
    )

    class Meta:
        unique_together = ('filiere', 'matiere')
        verbose_name = "Critère matière"
        verbose_name_plural = "Critères matières"

    def __str__(self):
        return f"{self.filiere.code} — {self.matiere.nom} (coef {self.coefficient})"


class Recommandation(models.Model):
    """Résultat du scoring automatique : adéquation élève ↔ filière."""

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='recommandations')
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='recommandations')
    score_notes = models.FloatField(default=0, help_text="Score /100 basé sur les notes")
    score_riasec = models.FloatField(default=0, help_text="Score /100 basé sur le profil RIASEC")
    score_final = models.FloatField(default=0, help_text="Score global pondéré /100")
    rang = models.PositiveSmallIntegerField(default=0)
    date_calcul = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('eleve', 'filiere')
        ordering = ['rang']
        verbose_name = "Recommandation"
        verbose_name_plural = "Recommandations"

    def __str__(self):
        return f"#{self.rang} {self.filiere.nom} pour {self.eleve} ({self.score_final}/100)"
