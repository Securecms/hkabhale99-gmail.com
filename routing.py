from django.urls import re_path
from intrusion.consumers import AlertsView
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter

websocket_urlpatterns = [
    re_path(r"ws/alerts/", AlertsView.as_asgi()),
]



# Include the AuthMiddlewareStack in the WebSocket routes
application = ProtocolTypeRouter({
    "websocket": AuthMiddlewareStack(
        URLRouter(
            websocket_urlpatterns
        )
    ),
})