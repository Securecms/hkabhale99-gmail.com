import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
import logging
from .models import rass_alerts , customer_info,alerts_notify, zone_status


from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.core.serializers import serialize
from asgiref.sync import sync_to_async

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

@receiver(post_save, sender=zone_status)
def zone_status_updated(sender, instance, **kwargs):

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        "add_alert",
        {
            "type": "zone_update",
            "panel_id": instance.Panel_id,
            "zone": instance.Zone_no,
            "status": instance.status
        }
    )


class AlertsView(AsyncWebsocketConsumer):
    async def connect(self):
        print('websocket connect')
        self.group_name = "add_alert"
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()
        print("WebSocket connection established")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
        print("WebSocket connection closed by server")

    async def receive(self, text_data=None, bytes_data=None):
        print("WebSocket received ghere closed")
        pass
    
    async def get_data(self, id):
        alert_data = await sync_to_async(rass_alerts.objects.filter(id=id).values('CUSTID_alert', 'Panel_id','site_name','alert_name','alert_gen_DandT','alert_rec_DandT').last)()
        
        return alert_data
    
    async def notify(self, event):
        try:
            print('flow is here')
            id = event['id']   
            alert_v = await self.get_data(id)
            print('alert_v',alert_v)
            await self.send(text_data=json.dumps(alert_v))
        except Exception as e:
            print(f"Error sending updates message: {e}")

    async def zone_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "zone",
            "panel_id": event["panel_id"],
            "zone": event["zone"],
            "status": event["status"]
        }))

   
   
          
   