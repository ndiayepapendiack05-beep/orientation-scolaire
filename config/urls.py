from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework.permissions import AllowAny
from eleves.views import RegisterView

schema_view = get_schema_view(
    openapi.Info(
        title="API Orientation Scolaire",
        default_version='v1',
        description="""
Système Intelligent d'Orientation Scolaire 🎓

Fonctionnalités :
- 👤 Profil complet de l'élève (notes, série du bac, centres d'intérêt)
- 🧠 Test psychotechnique RIASEC (intérêts professionnels)
- 🎯 Scoring automatique & recommandation de filières universitaires
- 📄 Génération de rapport PDF d'orientation
        """,
        contact=openapi.Contact(email="admin@orientation.sn"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[AllowAny],
)

urlpatterns = [
    path('', RedirectView.as_view(url='/app/', permanent=False)),
    path('admin/', admin.site.urls),

    # Auth JWT
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/register/', RegisterView.as_view(), name='register'),

    # API métier
    path('api/', include('eleves.urls')),
    path('api/', include('tests_orientation.urls')),
    path('api/', include('filieres.urls')),

    # Documentation Swagger
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),

    # Frontend (interface web)
    path('app/', include('frontend.urls')),
]
