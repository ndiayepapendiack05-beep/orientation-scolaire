from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Matiere(models.Model):
    """Matière scolaire évaluable (ex : Mathématiques, Physique-Chimie...)."""
    nom = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ['nom']
        verbose_name = "Matière"
        verbose_name_plural = "Matières"

    def __str__(self):
        return self.nom


class Eleve(models.Model):
    """Profil complet d'un élève en fin de lycée."""

    SERIE_CHOICES = [
        ('S1', 'S1 — Sciences Expérimentales (Maths)'),
        ('S2', 'S2 — Sciences Expérimentales (SVT)'),
        ('S3', 'S3 — Sciences et Techniques Industrielles'),
        ('L', "L — Lettres"),
        ('L2', 'L2 — Lettres (langues)'),
        ('G', 'G — Gestion'),
        ('T', 'T — Techniques'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='eleve')
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField(null=True, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    lycee = models.CharField(max_length=150, blank=True)
    serie_bac = models.CharField(max_length=5, choices=SERIE_CHOICES)
    annee_bac = models.PositiveIntegerField(help_text="Année d'obtention (ou prévue) du bac")
    centres_interet = models.TextField(
        blank=True,
        help_text="Description libre des centres d'intérêt de l'élève"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.get_serie_bac_display()})"

    @property
    def moyenne_generale(self):
        notes = self.notes.all()
        if not notes:
            return None
        return round(sum(n.moyenne for n in notes) / notes.count(), 2)


class Note(models.Model):
    """Moyenne d'un élève dans une matière donnée."""

    TRIMESTRE_CHOICES = [
        (1, '1er trimestre'),
        (2, '2ème trimestre'),
        (3, '3ème trimestre'),
    ]

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='notes')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='notes')
    trimestre = models.PositiveSmallIntegerField(choices=TRIMESTRE_CHOICES, default=1)
    moyenne = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Moyenne sur 20"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('eleve', 'matiere', 'trimestre')
        ordering = ['matiere__nom']
        verbose_name = "Note"
        verbose_name_plural = "Notes"

    def __str__(self):
        return f"{self.eleve} — {self.matiere} : {self.moyenne}/20"
