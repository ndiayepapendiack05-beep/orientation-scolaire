from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from eleves.models import Eleve


class Question(models.Model):
    """Question du test psychotechnique RIASEC (test d'intérêts professionnels de Holland)."""

    CATEGORIE_CHOICES = [
        ('R', 'Réaliste — travail manuel, technique, concret'),
        ('I', 'Investigateur — analyse, recherche, sciences'),
        ('A', 'Artistique — création, expression, originalité'),
        ('S', 'Social — aide, enseignement, relationnel'),
        ('E', 'Entreprenant — leadership, persuasion, business'),
        ('C', 'Conventionnel — organisation, rigueur, données'),
    ]

    enonce = models.CharField(max_length=255)
    categorie = models.CharField(max_length=1, choices=CATEGORIE_CHOICES)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre', 'id']
        verbose_name = "Question"
        verbose_name_plural = "Questions"

    def __str__(self):
        return f"[{self.categorie}] {self.enonce[:60]}"


class ReponseEleve(models.Model):
    """Réponse d'un élève à une question, sur une échelle de Likert 1 à 5."""

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='reponses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='reponses')
    valeur = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="1 = pas du tout d'accord, 5 = tout à fait d'accord"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('eleve', 'question')
        verbose_name = "Réponse"
        verbose_name_plural = "Réponses"

    def __str__(self):
        return f"{self.eleve} — Q{self.question_id} = {self.valeur}"


class ResultatRiasec(models.Model):
    """Profil RIASEC calculé d'un élève à partir de ses réponses."""

    eleve = models.OneToOneField(Eleve, on_delete=models.CASCADE, related_name='resultat_riasec')
    score_r = models.FloatField(default=0)
    score_i = models.FloatField(default=0)
    score_a = models.FloatField(default=0)
    score_s = models.FloatField(default=0)
    score_e = models.FloatField(default=0)
    score_c = models.FloatField(default=0)
    code_dominant = models.CharField(max_length=3, blank=True, help_text="Ex : 'IR', code des 2 dimensions dominantes")
    date_calcul = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Résultat RIASEC"
        verbose_name_plural = "Résultats RIASEC"

    def __str__(self):
        return f"{self.eleve} — {self.code_dominant}"

    def scores_dict(self):
        return {
            'R': self.score_r, 'I': self.score_i, 'A': self.score_a,
            'S': self.score_s, 'E': self.score_e, 'C': self.score_c,
        }
