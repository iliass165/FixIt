from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import MyDisponibiliteViewSet, ProfessionnelViewSet

router = DefaultRouter()
router.register("", ProfessionnelViewSet, basename="professionnel")
router.register("my-availability", MyDisponibiliteViewSet, basename="my-availability")

urlpatterns = [path("", include(router.urls))]
