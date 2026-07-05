from rest_framework.routers import DefaultRouter
from .views import QuestionViewSet, ResultatRiasecViewSet

router = DefaultRouter()
router.register(r'questions', QuestionViewSet)
router.register(r'resultats-riasec', ResultatRiasecViewSet, basename='resultat-riasec')
urlpatterns = router.urls
