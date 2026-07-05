from django.contrib import admin
from .models import Filiere, CritereMatiere, Recommandation


class CritereMatiereInline(admin.TabularInline):
    model = CritereMatiere
    extra = 1


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'domaine', 'duree_annees', 'riasec_profil']
    list_filter = ['domaine']
    search_fields = ['nom', 'code']
    inlines = [CritereMatiereInline]


@admin.register(Recommandation)
class RecommandationAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'filiere', 'rang', 'score_final', 'score_notes', 'score_riasec']
    list_filter = ['filiere']
