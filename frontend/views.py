from django.views.generic import TemplateView


class LoginView(TemplateView):
    template_name = 'frontend/login.html'


class RegisterPageView(TemplateView):
    template_name = 'frontend/register.html'


class DashboardView(TemplateView):
    template_name = 'frontend/dashboard.html'


class ProfilView(TemplateView):
    template_name = 'frontend/profil.html'


class NotesView(TemplateView):
    template_name = 'frontend/notes.html'


class TestRiasecView(TemplateView):
    template_name = 'frontend/test.html'


class FilieresView(TemplateView):
    template_name = 'frontend/filieres.html'


class RecommandationsView(TemplateView):
    template_name = 'frontend/recommandations.html'
