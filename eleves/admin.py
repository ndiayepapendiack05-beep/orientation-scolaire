from django.contrib import admin
from .models import Matiere, Eleve, Note


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code']
    search_fields = ['nom', 'code']


class NoteInline(admin.TabularInline):
    model = Note
    extra = 1


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'serie_bac', 'annee_bac', 'lycee', 'moyenne_generale']
    list_filter = ['serie_bac', 'annee_bac']
    search_fields = ['nom', 'prenom', 'lycee']
    inlines = [NoteInline]


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['eleve', 'matiere', 'trimestre', 'moyenne']
    list_filter = ['matiere', 'trimestre']
