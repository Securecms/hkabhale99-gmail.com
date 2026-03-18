"""
ASGI config for CMS_Project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.2/howto/deployment/asgi/
"""

# import os

# from django.core.asgi import get_asgi_application

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CMS_Project.settings')

# application = get_asgi_application()

"""
ASGI config for CMS_Project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.2/howto/deployment/asgi/
"""



import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CMS_Project.settings')
django.setup()

from django.urls import path
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from  routing import websocket_urlpatterns


from channels.security.websocket import AllowedHostsOriginValidator
from channels.sessions import SessionMiddlewareStack

application = ProtocolTypeRouter({

    "websocket": AllowedHostsOriginValidator(
        SessionMiddlewareStack(
            URLRouter(
                 websocket_urlpatterns
            )
        )
    ),

})