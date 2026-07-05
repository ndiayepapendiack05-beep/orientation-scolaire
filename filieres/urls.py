from rest_framework.routers import DefaultRouter
from .views import FiliereViewSet, CritereMatiereViewSet, RecommandationViewSet

router = DefaultRouter()
router.register(r'filieres', FiliereViewSet)
router.register(r'criteres-matieres', CritereMatiereViewSet)
router.register(r'recommandations', RecommandationViewSet, basename='recommandation')
urlpatterns = router.urls
