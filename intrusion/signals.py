# import json
# from channels.generic.websocket import AsyncWebsocketConsumer
# from channels.db import database_sync_to_async
# import logging
# from .models import rass_alerts , customer_info,alerts_notify


# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from channels.layers import get_channel_layer
# from asgiref.sync import async_to_sync
# from django.core.serializers import serialize
# from asgiref.sync import sync_to_async

# @receiver(post_save, sender=alerts_notify)
# def notification_created(sender, instance, created, **kwargs):
    
#     if created:
#         print("data is inserted")
#         channel_layer = get_channel_layer()
#         async_to_sync(channel_layer.group_send)(
#            'add_alert',
#             {
#                 "type": "notify",
#                 "id": instance.rass_id
#             }
#         )
