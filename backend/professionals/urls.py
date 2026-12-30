from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import MyDisponibiliteViewSet, MyProfileViewSet, ProfessionnelViewSet

router = DefaultRouter()
router.register("me", MyProfileViewSet, basename="my-profile")
router.register("", ProfessionnelViewSet, basename="professionnel")
router.register("my-availability", MyDisponibiliteViewSet, basename="my-availability")

urlpatterns = [path("", include(router.urls))]
