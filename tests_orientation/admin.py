from django.contrib import admin
from .models import Question, ReponseEleve, ResultatRiasec


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['enonce', 'categorie', 'ordre']
    list_filter = ['categorie']
    ordering = ['ordre']


@admin.register(ReponseEleve)
class ReponseEleveAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'question', 'valeur']
    list_filter = ['question__categorie']


@admin.register(ResultatRiasec)
class ResultatRiasecAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'code_dominant', 'score_r', 'score_i', 'score_a', 'score_s', 'score_e', 'score_c']
