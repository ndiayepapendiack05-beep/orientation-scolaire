from django.urls import path
from . import views

app_name = 'frontend'

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('inscription/', views.RegisterPageView.as_view(), name='register'),
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('profil/', views.ProfilView.as_view(), name='profil'),
    path('notes/', views.NotesView.as_view(), name='notes'),
    path('test/', views.TestRiasecView.as_view(), name='test'),
    path('filieres/', views.FilieresView.as_view(), name='filieres'),
    path('recommandations/', views.RecommandationsView.as_view(), name='recommandations'),
]
