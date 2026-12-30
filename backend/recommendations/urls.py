from django.urls import path
from .views import ForClientView, SimilarView

urlpatterns = [
    path("professionals/<int:pk>/similar/", SimilarView.as_view(), name="similar"),
    path("clients/<int:pk>/", ForClientView.as_view(), name="for-client"),
]
