from django.urls import path
from .views import MessagesView, NotificationsView

urlpatterns = [
    path("messages/", MessagesView.as_view(), name="chat-messages"),
    path("notifications/", NotificationsView.as_view(), name="notifications"),
]
