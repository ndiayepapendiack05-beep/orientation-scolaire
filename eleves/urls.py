from rest_framework.routers import DefaultRouter
from .views import MatiereViewSet, EleveViewSet, NoteViewSet

router = DefaultRouter()
router.register(r'matieres', MatiereViewSet)
router.register(r'eleves', EleveViewSet)
router.register(r'notes', NoteViewSet)
urlpatterns = router.urls
