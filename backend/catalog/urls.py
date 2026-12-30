from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CategorieViewSet, ServiceViewSet

router = DefaultRouter()
router.register("categories", CategorieViewSet, basename="categorie")
router.register("services", ServiceViewSet, basename="service")

urlpatterns = [path("", include(router.urls))]
