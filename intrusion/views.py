from django.shortcuts import redirect, render, HttpResponse
from intrusion import models
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.messages import get_messages 
from django.db.models import Q
import socket, errno
from datetime import datetime
from datetime import timedelta
from datetime import date
from pytz import timezone
from django.core import serializers
from django.template import RequestContext
from django.contrib.auth import authenticate
import os
import cv2
import csv
from django.core.paginator import Paginator
from django.forms.models import model_to_dict
from intrusion.models import zone_status, RASS_zone_8
from django.utils import timezone
# Create your views here.
     

def cmssv (request):

    if request.method=="POST":
    
        uname=request.POST['login-email']
        passwd=request.POST['login-password']
        user_obj = models.user_info.objects.all()
        for i in user_obj:
            if i.user_name==uname and i.user_pwd==passwd:
                if i.status == "active":

                    if i.Role=='Sadmin':
                        request.session['role']=i.Role
                        request.session['username']=i.user_name
                        request.session['id']=i.id
                        return redirect ('/SAMDash/')

                    elif i.Role=='Aadmin':
                        request.session['role']=i.Role
                        request.session['Username']=i.user_name
                        request.session['Admid']=i.admin_id
                        request.session['Id']=i.id
                        request.session['Max_Site']=i.max_site
                        request.session['admname']=i.f_name
                        return redirect ('/AMDash/')

                    elif i.Role=='NOCuser':
                        request.session['ID']=i.id
                        request.session['role']=i.Role
                        request.session['USername']=i.user_name
                        request.session['ADmid']=i.admin_id
                        return redirect ('/NOCDash/')

                    elif i.Role=='Super User':
                        request.session['iD']=i.id
                        request.session['role']=i.Role
                        request.session['USErname']=i.user_name
                        request.session['ADMid']=i.admin_id
                        request.session['Cus_id']=i.customer_id
                        return redirect ('/SUDash/')

                    elif i.Role=='User':
                        request.session['iDD']=i.id
                        request.session['role']=i.Role
                        request.session['USERname']=i.user_name
                        request.session['ADMId']=i.admin_id
                        request.session['CUS_id']=i.customer_id
                        return redirect ('/UDash/')
                else:
                    return redirect('/CMS-SV/')

    return render (request, 'login.html')






def SAMDash (request):                                                                                                         #redirecting to Super admin dash
    if request.session.get('role') == 'Sadmin':
        admin_no = models.user_info.objects.filter(Role="Aadmin").count()
        site_no = models.sites.objects.all().count()
        return render (request, 'SAMDash/SAMDash.html', {'admin_no':admin_no, 'site_no':site_no})
    return render (request, 'error.html')  

def createUser (request): 
    if request.session.get('role') == 'Sadmin':                                    #this page let you create and update admin and remove admin.
        adm_view = models.user_info.objects.all().filter(Role="Aadmin")                                              
        return render (request, 'SAMDash/createadmin.html',{'adm_view_key':adm_view})
    return render (request, 'error.html') 

def SendCmd (request):
    if request.session.get('role') == 'Sadmin':                                   #this page will let the super admin send command to any panel. 
        return render (request, 'SAMDash/sendcmd.html') 
    return render (request, 'error.html')

def ViewSites (request):
    if request.session.get('role') == 'Sadmin':                                   #this page will let the super admin view alerts admin wise. that is first select admin then you will view its alerts page.
        return render (request, 'SAMDash/ViewSites.html') 
    return render (request, 'error.html')





def AMDash (request):
    if request.session.get('role') == 'Aadmin':                                    #redirecting to admin dash
        total_customer = models.customer_info.objects.filter(Admin_id=request.session.get('Admid')).count()
        sites_assigned = models.sites.objects.filter(ADMID=request.session.get('Admid')).count()
        admin_info = models.user_info.objects.get(admin_id=request.session.get('Admid'),Role=request.session.get('role'))
        sites_remain = int(admin_info.max_site ) - int(sites_assigned)
        storage = messages.get_messages(request)
        return render (request, 'AMDash/AMDash.html', {'message':storage,'total_customer':total_customer, 'sites_assigned':sites_assigned, 'sites_remain':sites_remain})
    return render (request, 'error.html')

def createnoc (request):
    if request.session.get('role') == 'Aadmin':                                    #redirecting to create noc page to create NOC user.
        noc_view = models.user_info.objects.all().filter(Role="NOCuser",admin_id=request.session.get('Admid')) 
        return render (request, 'AMDash/createnoc.html',{'noc_view_key':noc_view})
    return render (request, 'error.html')


def alerts (request):
    if request.session.get('role') == 'Aadmin':                                    #this page will make you choose a customer, then once you click on the customer, you will redirected to it alerts page.                    
        cust_view = models.customer_info.objects.all()
        return render (request, 'AMDash/alerts.html',{'cust_view_key':cust_view})  
    return render (request, 'error.html')


def openview (request, Customer_id):
    if request.session.get('role') == 'Aadmin':
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        print("page_count",page_count)
        from django.core.paginator import Paginator
        request.session['adm_view_cust_id']=Customer_id
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('adm_view_cust_id'), status="open").order_by('-id')
        paginator = Paginator(alert_views, 100)  # Show 10 alerts per page
        print('paginator',paginator)
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        has_next_page = alert_view.has_next()
        return render (request, 'AMDash/openview.html',{'alert_view_key':alert_view,'has_next_page':has_next_page})                                                 #this page will let you create customer and users per customer
    return render (request, 'error.html')

def openviewpage (request, Customer_id):
    if request.session.get('role') == 'Aadmin':
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        print(type(page_count))
        from django.core.paginator import Paginator
        request.session['adm_view_cust_id']=Customer_id
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('adm_view_cust_id'), status="open").order_by('-id')
        print('length',len(alert_views))
        paginator = Paginator(alert_views, 100)  # Show 10 alerts per page
        print('paginator',paginator)
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        has_next_page = alert_view.has_next()
        #serialized_alerts = serializers.serialize('json', alert_view)
        alert_data = [model_to_dict(alert) for alert in alert_view]
        print("lengthof data",len(alert_data))
        if not has_next_page and page_number != int(1):
            print('response is this')
            return HttpResponse()
        else:
            #return JsonResponse(serialized_alerts,safe=False)   
            return JsonResponse({'alerts': alert_data})                                          #this page will let you create customer and users per customer
    return render (request, 'error.html')

#def openalertjson (request):         #when getting whole bunch of data as json
    #if request.session.get('role') == 'Aadmin':
     #   alert_vieww = models.rass_alerts.objects.values().filter(CUSTID_alert=C_id, status="open")
      #  alert_view_json = list(alert_vieww)
       # return JsonResponse(alert_view_json, safe=False)
   # return render (request, 'error.html')


def openalertjsonre (request):      #when getting just one entry as json
    if request.session.get('role') == 'Aadmin':
        alert_v = models.rass_alerts.objects.values().filter(CUSTID_alert=request.session.get('adm_view_cust_id'), status="open").last()
        
        #alert_json = list(alert_v)
        #print(alert_json)
        return JsonResponse(alert_v, safe=False)
    return render (request, 'error.html')


def closeview (request, CUSTID_alert):
    if request.session.get('role') == 'Aadmin':       
        close_view = models.rass_alerts.objects.all().filter(CUSTID_alert=CUSTID_alert, status="close").order_by('-id')
        return render (request, 'AMDash/closeview.html',{'close_view_key':close_view})                                                 #this page will let you create customer and users per customer
    return render (request, 'error.html')



def closeopenalert (request, id):    
    alert_info = models.rass_alerts.objects.get(id=id)
    site_info = models.sites.objects.get(Panel_ID=alert_info.Panel_id)
    if request.session.get('role') == 'Aadmin': 
        return render (request, 'AMDash/closingalert.html', {'alert_info':alert_info,'site_info':site_info})                                                 #this page will let you create customer and users per customer
    else:
        return render(request, 'error.html')


def closeopenalertupdate (request, id):
    if request.method=="POST":
        reason=request.POST['reason']
        email_veri = request.POST['email-yn']
        tway_veri = request.POST['tway-yn']
        tway_name = request.POST['tw_name']
        comment = request.POST['comment']
        d = date.today()
        clo_d = d.strftime("%d-%m-%Y")
        ind_time = datetime.now(timezone("Asia/Kolkata"))
        close_time = str(ind_time.hour)+":"+str(ind_time.minute)+":"+str(ind_time.second)
        close_alert = models.rass_alerts.objects.filter(id=id).update(status="close",close_reason=reason,Email_sentORnot=email_veri,Two_way_doneORnot=tway_veri,Two_way_person_name=tway_name,comment=comment,close_date=clo_d,closing_person=request.session.get('role'),closing_timing=close_time)
    
    return redirect ('/open-alert/'+request.session['adm_view_cust_id'])

def camview (request, id):
    if request.method == "POST":
        channel=request.POST['channel']
        stream=request.POST['stream']
        alert_info = models.rass_alerts.objects.get(id=id)
        site_info = models.sites.objects.get(Panel_ID=alert_info.Panel_id)
    if request.session.get('role') == 'Aadmin':
        dvr_check = os.system("ping -c 1 " + site_info.DVR_IP)
        if dvr_check == 0:
            dvr_brand = site_info.DVR_Brand
            dvr_ip = site_info.DVR_IP
            dvr_username = site_info.DVR_username
            dvr_password = site_info.DVR_password
            if dvr_brand == "Hikvision":
                testcam = cv2.VideoCapture("rtsp://"+dvr_username+":"+dvr_password+"@"+dvr_ip+":554/Streaming/Channels/"+channel+"02")   #this for cpplus #where in 101, 1=cam channel, 0=just syntax, 1=main stream and if it was ending with 2(102), then it mean substream.

                while True:
                    ret, frame = testcam.read()
                    if not ret:
                        break
                    cv2.imshow('Cam View', frame)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam View', 1) < 1:
                        return redirect ('/open-alert/'+request.session.get('adm_view_cust_id'))
                        break
                                                                #this page will let you create customer and users per customer
            if dvr_brand == "CP-Plus":
                testcam = cv2.VideoCapture("rtsp://"+dvr_username+":"+dvr_password+"@"+dvr_ip+":554/cam/realmonitor?channel="+channel+"&subtype=1")
                
                while True:
                    ret, frame = testcam.read()
                    if not ret:
                        break
                    cv2.imshow('Cam View', frame)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam View', 1) < 1:
                        return redirect ('/open-alert/'+request.session.get('adm_view_cust_id'))
                        break
        else:
            messages.error(request, 'Communication Failed!')
            return redirect ('/open-alert/'+request.session.get('adm_view_cust_id'))                    
    else:
        return render(request, 'error.html')

def sites (request):
    if request.session.get('role') == 'Aadmin':                                    #this page will let you add sites, remove sites and edit sites.
        cust_view = models.customer_info.objects.all()
        site_view = models.sites.objects.all()
        return render (request, 'AMDash/sites.html',{'cust_view_key':cust_view,'site_view_key':site_view})
    return render (request, 'error.html')


def createcustomer (request):
    if request.session.get('role') == 'Aadmin':
        cust_view = models.customer_info.objects.all()
        usr_view = models.user_info.objects.all().filter(Q(Role="Super User")| Q(Role="User"))
        return render (request, 'AMDash/createcustomer.html',{'cust_view_key':cust_view,'usr_view_key':usr_view})                                                                   #this page will let you create customer and users per customer
    return render (request, 'error.html')


def command (request):  
    if request.session.get('role') == 'Aadmin':
        cust_view = models.customer_info.objects.all()                                    #this page will let to send commands to the panel by selecting customer and then select site. 
        return render (request, 'AMDash/command.html',{'cust_view_key':cust_view})
    return render (request, 'error.html')


def cmdsite (request, Customer_id):
    if request.session.get('role') == 'Aadmin':
        request.session['adm_cust_id_cmd_site'] = Customer_id
        site_list = models.sites.objects.all().filter(CUSTID=request.session.get('adm_cust_id_cmd_site'))
        storage = messages.get_messages(request)
        return render (request, 'AMDash/cmdsite.html',{'site_list_key':site_list, 'message':storage})
    return render (request, 'error.html')


def ping_check(request, id):
    ip_info = models.sites.objects.get(id=id)
    router_check = os.system("ping -c 1 " + ip_info.Router_IP)
    panel_check = os.system("ping -c 1 " + ip_info.Panel_IP)
    if router_check == 0 and panel_check == 0:
        messages.success(request, 'Site Online!')
    elif router_check == 0 and panel_check != 0:
        messages.warning(request, 'Panel is Offline!')
    else:
        messages.error(request, 'Site Offline!')
    return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))

            


def sncmd (request, Panel_ID):
    if request.method == "POST":
        cmd = request.POST['cmd']
        zone = request.POST['zone']
        site_in = models.sites.objects.get(Panel_ID=Panel_ID)
        global encmsg
        now = datetime.now()
        today = date.today()
        d1 = today.strftime("%m-%d-%Y")
        current_time = now.strftime("%H:%M:%S")
        time_span="_"+current_time+","+d1
            
        panel = Panel_ID
        panel_ip = site_in.Panel_IP
        print(panel_ip)
        panel_model = site_in.Panel_Model
            
        crc_allarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|A]'
        crc_disarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|D]'
        crc_peri='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|P]'
        crc_siON='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|1]'
        crc_siOFF='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|0]'
        crc_reset='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|000]'
        crc_bypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|1]'
        crc_unbypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|0]'

        if cmd == "All Arm" and panel_model == "rass_8zone":
            msg ='\n'+crc_allarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
            
            
        elif cmd == "Periarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_peri+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Disarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_disarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Siren On" and panel_model == "rass_8zone":
            msg ='\n'+crc_siON+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Siren Off" and panel_model == "rass_8zone":
            msg ='\n'+crc_siOFF+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Reset" and panel_model == "rass_8zone":
            msg ='\n'+crc_reset+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Bypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_bypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
        elif cmd == "Unbypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_unbypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Panel Issue Found!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))
    return redirect ('/cmdsite/'+request.session.get('adm_cust_id_cmd_site'))


def reports (request): 
    if request.session.get('role') == 'Aadmin':                                    #this page will let you choose customer to download reports and once customer is selected, you will be redireted to generate-report.
        open_obj = models.rass_alerts.objects.filter(ADMID_alert=request.session.get('Admid'),status="open").count()
        close_obj = models.rass_alerts.objects.filter(ADMID_alert=request.session.get('Admid'),status="close").count()
        total_alerts = models.rass_alerts.objects.filter(ADMID_alert=request.session.get('Admid')).count()
        Site_obj = models.sites.objects.filter(ADMID=request.session.get('Admid')).count()
        d = date.today()
        d_today = d.strftime("%Y-%m-%d")
        last_week_cond = d - timedelta(days=7)
        last_week_date = last_week_cond.strftime("%Y-%m-%d")
        today_alert = models.rass_alerts.objects.filter(ADMID_alert=request.session.get('Admid'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()
        total_alerts_weekly = models.rass_alerts.objects.filter(ADMID_alert=request.session.get('Admid'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        critical_weekly_alert = models.rass_alerts.objects.filter(Q(alert_name="Panic Alarm") | Q(alert_name="Motion(PIR) Sensor") | Q(alert_name="Shutter Opened") |  Q(alert_name="MCS-Main-Door Opened") | Q(alert_name="Strong-Room Opened"),ADMID_alert=request.session.get('Admid'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        critical_today_alert = models.rass_alerts.objects.filter(Q(alert_name="Panic Alarm") | Q(alert_name="Motion(PIR) Sensor") | Q(alert_name="Shutter Opened") |  Q(alert_name="MCS-Main-Door Opened") | Q(alert_name="Strong-Room Opened"),ADMID_alert=request.session.get('Admid'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()
        non_critical_weekly = models.rass_alerts.objects.filter(Q(alert_name="MCS Sensor") | Q(alert_name="Armed") | Q(alert_name="PeriArmed") |  Q(alert_name="Panel-Opened") | Q(alert_name="Disarmed - U1") | Q(alert_name="Disarmed-Remote"),ADMID_alert=request.session.get('Admid'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        non_critical_today = models.rass_alerts.objects.filter(Q(alert_name="MCS Sensor") | Q(alert_name="Armed") | Q(alert_name="PeriArmed") |  Q(alert_name="Panel-Opened") | Q(alert_name="Disarmed - U1") | Q(alert_name="Disarmed-Remote"),ADMID_alert=request.session.get('Admid'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()

        storage = messages.get_messages(request)
        return render (request, 'AMDash/reports.html', {'today_alert':today_alert,'non_critical_today':non_critical_today,'non_critical_weekly':non_critical_weekly,'critical_today_alert':critical_today_alert,'critical_weekly_alert':critical_weekly_alert,'open_obj':open_obj,'close_obj':close_obj,'Site_obj':Site_obj,'message':storage, 'total_alerts':total_alerts, 'total_alerts_weekly':total_alerts_weekly}) 
    return render (request, 'error.html')

def month_report_excel (request):
    if request.session.get('role') == 'Aadmin':
        if request.method == "POST":
            panel_id = request.POST['panel_id']
            month = request.POST['month']
            year = request.POST['year']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_month=month,Gen_year=year)
            else:
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_month=month,Gen_year=year,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person','Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/reports/')


def custom_report_excel (request):
    if request.session.get('role') == 'Aadmin':
        if request.method == "POST":
            panel_id = request.POST['panel_id']
            from_date = request.POST['from_date']
            to_date = request.POST['to_date']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_date__gte=from_date,Gen_date__lte=to_date)
            else:
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_date__gte=from_date,Gen_date__lte=to_date,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person', 'Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/reports/')
                

def all_custom_report_excel (request):
    if request.session.get('role') == 'Aadmin':
        if request.method == "POST":
            from_date = request.POST['from_date']
            to_date = request.POST['to_date']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('adm_view_cust_id'),Gen_date__gte=from_date,Gen_date__lte=to_date)
            else:
                month_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('adm_view_cust_id'),Gen_date__gte=from_date,Gen_date__lte=to_date,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person', 'Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/reports/')





def NOCDash (request):
    if request.session.get('role') == 'NOCuser':
        return render (request, 'NOCDash/NOCDash.html')
    return render (request, 'error.html')

def Alerts (request):
    if request.session.get('role') == 'NOCuser':
        return render (request, 'NOCDash/alerts.html')
    return render (request, 'error.html')

def Sites (request):
    if request.session.get('role') == 'NOCuser':
        return render (request, 'NOCDash/sites.html')
    return render (request, 'error.html')

def Reports (request):
    if request.session.get('role') == 'NOCuser':
        return render (request, 'NOCDash/reports.html')
    return render (request, 'error.html')

def Command (request):
    if request.session.get('role') == 'NOCuser':
        return render (request, 'NOCDash/command.html')
    return render (request, 'error.html')
    





def SUDash (request):                                                                                                            #redirecting to super user dash
    if request.session.get('role') == 'Super User':
        total_site = models.sites.objects.filter(CUSTID=request.session.get('Cus_id')).count()
        total_open_alert = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'), status="open").count()
        total_close_alert = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'), status="close").count()
        return render (request, 'SUDash/SUDash.html', {'total_site':total_site,'total_open_alert':total_open_alert,'total_close_alert':total_close_alert})
    return render (request, 'error.html')

def viewalerts (request):
    if request.session.get('role') == 'Super User':
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'), status="open").order_by('-id')
        storage = messages.get_messages(request)
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        paginator = Paginator(alert_views, 100)  
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        return render (request, 'SUDash/viewalerts.html',{'alert_view_key':alert_view,'message':storage})                                                                        #this page will let view live alerts of the added site of your company
    return render (request, 'error.html')

def viewalertspage (request):
    if request.session.get('role') == 'Super User':
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'), status="open").order_by('-id')
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        storage = messages.get_messages(request)
        paginator = Paginator(alert_views, 100) 
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        has_next_page = alert_view.has_next()
        # serialized_alerts = serializers.serialize('json', alert_view)
        alert_data = [model_to_dict(alert) for alert in alert_view]
        print("lengthof data",len(alert_data))
        if not has_next_page and page_number != int(1):
            print('response is this')
            return HttpResponse()
        else:
            #return JsonResponse(serialized_alerts,safe=False)   
            return JsonResponse({'alerts': alert_data})                     #this page will let view live alerts of the added site of your company
    return render (request, 'error.html')

def viewalertjsonre (request):   #for checking new alert
    if request.session.get('role') == 'Super User':
        alert_v = models.rass_alerts.objects.values().filter(CUSTID_alert=request.session.get('Cus_id'), status="open").last()
        return JsonResponse(alert_v, safe=False)
    return render (request, 'error.html')

def closealert (request, id):    
    alert_info = models.rass_alerts.objects.get(id=id)
    site_info = models.sites.objects.get(Panel_ID=alert_info.Panel_id)
    if request.session.get('role') == 'Super User':
        return render (request, 'SUDash/closealert.html', {'alert_info':alert_info,'site_info':site_info})                                                 #this page will let you create customer and users per customer
    else:
        return render(request, 'error.html')


def closealertupdate (request, id):
    if request.method=="POST":
        reason=request.POST['reason']
        email_veri = request.POST['email-yn']
        tway_veri = request.POST['tway-yn']
        tway_name = request.POST['tw_name']
        comment = request.POST['comment']
        d = date.today()
        clo_d = d.strftime("%d-%m-%Y")  
        ind_time = datetime.now(timezone("Asia/Kolkata"))
        close_time = str(ind_time.hour)+":"+str(ind_time.minute)+":"+str(ind_time.second)  
        close_alert = models.rass_alerts.objects.filter(id=id).update(status="close",close_reason=reason,Email_sentORnot=email_veri,Two_way_doneORnot=tway_veri,Two_way_person_name=tway_name,comment=comment,close_date=clo_d,closing_person=request.session.get('role'),closing_timing=close_time)
    
    return redirect ('/view-alerts/')


def closealertview (request, CUSTID_alert):
    if request.session.get('role') == 'Super User':       
        close_view = models.rass_alerts.objects.all().filter(CUSTID_alert=CUSTID_alert, status="close").order_by('-id')
        return render (request, 'SUDash/closedalert.html',{'close_view_key':close_view})                                                 #this page will let you create customer and users per customer
    return render (request, 'error.html')

def camviewSU (request, id):
    if request.method == "POST":
        channelSU=request.POST['channel']
        streamSU=request.POST['stream']
        alert_infoSU = models.rass_alerts.objects.get(id=id)
        site_infoSU = models.sites.objects.get(Panel_ID=alert_infoSU.Panel_id)
    if request.session.get('role') == 'Super User':
        dvr_check = os.system("ping -c 1 " + site_infoSU.DVR_IP)
        if dvr_check == 0:
            dvr_brandSU = site_infoSU.DVR_Brand
            dvr_ipSU = site_infoSU.DVR_IP
            dvr_usernameSU = site_infoSU.DVR_username
            dvr_passwordSU = site_infoSU.DVR_password
            if dvr_brandSU == "Hikvision":
                testcamSU = cv2.VideoCapture("rtsp://"+dvr_usernameSU+":"+dvr_passwordSU+"@"+dvr_ipSU+":554/Streaming/Channels/"+channelSU+"02")   #this for cpplus #where in 101, 1=cam channel, 0=just syntax, 1=main stream and if it was ending with 2(102), then it mean substream.
                
                while True:
                    retSU, frameSU = testcamSU.read()
                    if not retSU:
                        break
                    cv2.imshow('Cam-View', frameSU)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam-View', 1) < 1:
                        return redirect ('/view-alerts/')
                        break
       
            if dvr_brandSU == "CP-Plus":
                testcamSU = cv2.VideoCapture("rtsp://"+dvr_usernameSU+":"+dvr_passwordSU+"@"+dvr_ipSU+":554/cam/realmonitor?channel="+channelSU+"&subtype=1")
                
                while True:
                    retSU, frameSU = testcamSU.read()
                    if not retSU:
                        break
                    cv2.imshow('Cam-View', frameSU)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam-View', 1) < 1:
                        return redirect ('/view-alerts/')
                        break
        else:
            messages.error(request, 'Communication Failed!')
            return redirect ('/view-alerts/')
              
    else:
        return render(request, 'error.html')



def viewsites (request):
    if request.session.get('role') == 'Super User':
        site_v = models.sites.objects.filter(CUSTID=request.session.get('Cus_id'))
        return render (request, 'SUDash/viewsites.html',{'site_view_key':site_v})                                                                         #this page will let you view all the added sites of your company 
    return render (request, 'error.html')

def siteinfo (request, id):
    if request.session.get('role') == 'Super User':
        site_v = models.sites.objects.get(id=id)
        return render (request, 'SUDash/siteinfo.html',{'site_view_key':site_v})                                                                         #this page will let you view all the added sites of your company 
    return render (request, 'error.html')


def sendcommand (request):
    if request.session.get('role') == 'Super User':
        site_list = models.sites.objects.all().filter(CUSTID=request.session.get('Cus_id'))
        storage = messages.get_messages(request)
        return render (request, 'SUDash/sendcommand.html',{'site_list_key':site_list, 'message':storage})
    return render (request, 'error.html')


def pingcheck(request, id):
    ip_info = models.sites.objects.get(id=id)
    router_check = os.system("ping -c 1 " + ip_info.Router_IP)
    panel_check = os.system("ping -c 1 " + ip_info.Panel_IP)
    if router_check == 0 and panel_check == 0:
        messages.success(request, 'Site Online!')
    elif router_check == 0 and panel_check != 0:
        messages.warning(request, 'Panel is Offline!')
    else:
        messages.error(request, 'Site Offline!')
    return redirect ('/send-command/')


def sncmdSU (request, Panel_ID):
    if request.method == "POST":
        cmd = request.POST['cmd']
        zone = request.POST['zone']
        site_in = models.sites.objects.get(Panel_ID=Panel_ID)
        global encmsg
        now = datetime.now()
        today = date.today()
        d1 = today.strftime("%m-%d-%Y")
        current_time = now.strftime("%H:%M:%S")
        time_span="_"+current_time+","+d1
            
        panel = Panel_ID
        panel_ip = site_in.Panel_IP
        print(panel_ip)
        panel_model = site_in.Panel_Model
            
        crc_allarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|A]'
        crc_disarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|D]'
        crc_peri='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|P]'
        crc_siON='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|1]'
        crc_siOFF='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|0]'
        crc_reset='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|000]'
        crc_bypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|1]'
        crc_unbypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|0]'

        if cmd == "All Arm" and panel_model == "rass_8zone":
            msg ='\n'+crc_allarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Periarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_peri+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Disarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_disarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Siren On" and panel_model == "rass_8zone":
            msg ='\n'+crc_siON+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Siren Off" and panel_model == "rass_8zone":
            msg ='\n'+crc_siOFF+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Reset" and panel_model == "rass_8zone":
            msg ='\n'+crc_reset+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Bypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_bypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
        elif cmd == "Unbypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_unbypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-command/')
    return redirect ('/send-command/')




def generatereports (request):
    if request.session.get('role') == 'Super User':
        open_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),status="open").count()
        close_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),status="close").count()
        total_alerts = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id')).count()
        Site_obj = models.sites.objects.filter(CUSTID=request.session.get('Cus_id')).count()
        d = date.today()
        d_today = d.strftime("%Y-%m-%d")
        last_week_cond = d - timedelta(days=7)
        last_week_date = last_week_cond.strftime("%Y-%m-%d")
        today_alert = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()
        total_alerts_weekly = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        critical_weekly_alert = models.rass_alerts.objects.filter(Q(alert_name="Panic Alarm") | Q(alert_name="Motion(PIR) Sensor") | Q(alert_name="Shutter Opened") |  Q(alert_name="MCS-Main-Door Opened") | Q(alert_name="Strong-Room Opened"),CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        critical_today_alert = models.rass_alerts.objects.filter(Q(alert_name="Panic Alarm") | Q(alert_name="Motion(PIR) Sensor") | Q(alert_name="Shutter Opened") |  Q(alert_name="MCS-Main-Door Opened") | Q(alert_name="Strong-Room Opened"),CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()
        non_critical_weekly = models.rass_alerts.objects.filter(Q(alert_name="MCS Sensor") | Q(alert_name="Armed") | Q(alert_name="PeriArmed") |  Q(alert_name="Panel-Opened") | Q(alert_name="Disarmed - U1") | Q(alert_name="Disarmed-Remote"),CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=last_week_date,Gen_date__lte=d_today).count()
        non_critical_today = models.rass_alerts.objects.filter(Q(alert_name="MCS Sensor") | Q(alert_name="Armed") | Q(alert_name="PeriArmed") |  Q(alert_name="Panel-Opened") | Q(alert_name="Disarmed - U1") | Q(alert_name="Disarmed-Remote"),CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=d_today,Gen_date__lte=d_today).count()
        storage = messages.get_messages(request)

        return render (request, 'SUDash/generatereports.html',{'non_critical_today':non_critical_today,'non_critical_weekly':non_critical_weekly,'critical_today_alert':critical_today_alert,'critical_weekly_alert':critical_weekly_alert,'open_obj':open_obj,'close_obj':close_obj,'today_alert':today_alert,'message':storage, 'total_alerts':total_alerts, 'total_alerts_weekly':total_alerts_weekly})                                                                   #this will let you search panel and download alerts reports, weekly, monthly, ramdom date and current date.
    return render (request, 'error.html')



def month_report_excel_SU (request):
    if request.session.get('role') == 'Super User':
        if request.method == "POST":
            panel_id = request.POST['panel_id']
            month = request.POST['month']
            year = request.POST['year']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_month=month,Gen_year=year)
            else:
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_month=month,Gen_year=year,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person', 'Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/generate-reports/')


def custom_report_excel_SU (request):
    if request.session.get('role') == 'Super User':
        if request.method == "POST":
            panel_id = request.POST['panel_id']
            from_date = request.POST['from_date']
            to_date = request.POST['to_date']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_date__gte=from_date,Gen_date__lte=to_date)
            else:
                month_obj = models.rass_alerts.objects.filter(Panel_id=panel_id,Gen_date__gte=from_date,Gen_date__lte=to_date,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person', 'Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/generate-reports/')



def all_custom_report_excel_SU (request):
    if request.session.get('role') == 'Super User':
        if request.method == "POST":
            from_date = request.POST['from_date']
            to_date = request.POST['to_date']
            status = request.POST['status']
            if status == "both":
                month_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=from_date,Gen_date__lte=to_date)
            else:
                month_obj = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('Cus_id'),Gen_date__gte=from_date,Gen_date__lte=to_date,status=status)
            
            if month_obj.exists():
            
                #generate file of csv format
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = 'attachment; filename="AlertReport.csv"'

                #create a writer that will write your data
                writer = csv.writer(response)

                #add column heading of csv file 
                writer.writerow(['Panel ID','Site Name','Alert Name','Alert Generation Date','Alert Generation Month', 'Alert Generation Year','Alert Generation Time','Alert Receiving Time','Alert Status','Two-Way Done','Email Sent','Alert Closing Reason','Alert Closing Date','Alert Closing Person','Alert Closing Timing'])

                #loop through alert object to write info into csv file
                for i in month_obj:
                    writer.writerow([i.Panel_id, i.site_name, i.alert_name, i.Gen_date, i.Gen_month, i.Gen_year, i.alert_gen_DandT, i.alert_rec_DandT, i.status, i.Two_way_doneORnot, i.Email_sentORnot, i.close_reason, i.close_date, i.closing_person, i.closing_timing])
                
                return response
            else:
                messages.error(request, 'Sorry! No Data Found')
                return redirect ('/generate-reports/')



def UDash (request):                                                                                                             #redirecting to user dash 
    if request.session.get('role') == 'User':
        total_site = models.sites.objects.filter(CUSTID=request.session.get('CUS_id')).count()
        total_open_alert = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('CUS_id'), status="open").count()
        total_close_alert = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('CUS_id'), status="close").count()
        return render (request, 'UDash/UDash.html',{'total_site':total_site,'total_open_alert':total_open_alert,'total_close_alert':total_close_alert})
    return render (request, 'error.html')

def zonestatus (request):
    if request.session.get('role') == 'Aadmin':
        all_sites = models.sites.objects.all()
        for site in all_sites:
            site.No_of_zones = int(site.No_of_zones) if site.No_of_zones else 16
        all_zones = models.zone_status.objects.all()

        context = {
            "sites": all_sites,
            "zones": all_zones
        }

        return render(request,'AMDash/zonestatus.html',context)
        # sites_zones_status = models.sites.objects.filter(CUSTID=request.session.get('CUS_id')).order_by('-id')
        # return render (request, 'AMDash/zonestatus.html',{'sites_zones_status_key':sites_zones_status})
    return render (request, 'error.html')

def viewalert (request):
    if request.session.get('role') == 'User':
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('CUS_id'), status="open").order_by('-id')
        storage = messages.get_messages(request) 
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        paginator = Paginator(alert_views, 100)  # Show 10 alerts per page
        print('paginator',paginator)
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        return render (request, 'UDash/viewalert.html',{'alert_view_key':alert_view,'message':storage})
    return render (request, 'error.html')


def viewalertpage (request):
    if request.session.get('role') == 'User':
        alert_views = models.rass_alerts.objects.filter(CUSTID_alert=request.session.get('CUS_id'), status="open").order_by('-id')
        storage = messages.get_messages(request) 
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        paginator = Paginator(alert_views, 100) 
        page_number = int(page_count)
        alert_view = paginator.get_page(page_number)
        has_next_page = alert_view.has_next()
        serialized_alerts = serializers.serialize('json', alert_view)
        alert_data = [model_to_dict(alert) for alert in alert_view]
        print("lengthof data",len(alert_data))
        if not has_next_page and page_number != int(1):
            print('response is this user')
            return HttpResponse()
        else:
            #return JsonResponse(serialized_alerts,safe=False)   
            return JsonResponse({'alerts': alert_data}) 
        
        
    return render (request, 'error.html')

def viewalertjsonreU (request):   #for checking new alert
    if request.session.get('role') == 'User':
        alert_v = models.rass_alerts.objects.values().filter(CUSTID_alert=request.session.get('CUS_id'), status="open").last()
        return JsonResponse(alert_v, safe=False)
    return render (request, 'error.html')

def closealertviewU (request, CUSTID_alert):
    if request.session.get('role') == 'User':       
        close_view = models.rass_alerts.objects.all().filter(CUSTID_alert=CUSTID_alert, status="close").order_by('-id')
        return render (request, 'UDash/closedalert.html',{'close_view_key':close_view})                                                 #this page will let you create customer and users per customer
    return render (request, 'error.html')


def closealertU (request, id):    
    alert_info = models.rass_alerts.objects.get(id=id)
    site_info = models.sites.objects.get(Panel_ID=alert_info.Panel_id)
    if request.session.get('role') == 'User':
        return render (request, 'UDash/closealert.html', {'alert_info':alert_info,'site_info':site_info})                                                 #this page will let you create customer and users per customer
    else:
        return render(request, 'error.html')


def closealertupdateU (request, id):
    if request.method=="POST":
        reason=request.POST['reason']
        email_veri = request.POST['email-yn']
        tway_veri = request.POST['tway-yn']
        tway_name = request.POST['tw_name']
        comment = request.POST['comment']
        d = date.today()
        clo_d = d.strftime("%d-%m-%Y")    
        ind_time = datetime.now(timezone("Asia/Kolkata"))
        close_time = str(ind_time.hour)+":"+str(ind_time.minute)+":"+str(ind_time.second)
        close_alert = models.rass_alerts.objects.filter(id=id).update(status="close",close_reason=reason,Email_sentORnot=email_veri,Two_way_doneORnot=tway_veri,Two_way_person_name=tway_name,comment=comment,close_date=clo_d,closing_person=request.session.get('role'),closing_timing=close_time)
        
    return redirect ('/view-alert/')


def camviewU (request, id):
    if request.method == "POST":
        channelU=request.POST['channel']
        streamU=request.POST['stream']
        alert_infoU = models.rass_alerts.objects.get(id=id)
        site_infoU = models.sites.objects.get(Panel_ID=alert_infoU.Panel_id)
    if request.session.get('role') == 'User':
        dvr_check = os.system("ping -c 1 " + site_infoU.DVR_IP)
        if dvr_check == 0:
            dvr_brandU = site_infoU.DVR_Brand
            dvr_ipU = site_infoU.DVR_IP
            dvr_usernameU = site_infoU.DVR_username
            dvr_passwordU = site_infoU.DVR_password
            if dvr_brandU == "Hikvision":
                testcamU = cv2.VideoCapture("rtsp://"+dvr_usernameU+":"+dvr_passwordU+"@"+dvr_ipSU+":554/Streaming/Channels/"+channelU+"02")   #this for cpplus #where in 101, 1=cam channel, 0=just syntax, 1=main stream and if it was ending with 2(102), then it mean substream.
                
                while True:
                    retU, frameU = testcamU.read()
                    if not retU:
                        break
                    cv2.imshow('Cam-View', frameU)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam-View', 1) < 1:
                        return redirect ('/view-alert/')
                        break
       
            if dvr_brandU == "CP-Plus":
                testcamU = cv2.VideoCapture("rtsp://"+dvr_usernameU+":"+dvr_passwordU+"@"+dvr_ipU+":554/cam/realmonitor?channel="+channelU+"&subtype=1")
                
                while True:
                    retU, frameU = testcamU.read()
                    if not retU:
                        break
                    cv2.imshow('Cam-View', frameU)
                    cv2.waitKey(1)
                    if cv2.getWindowProperty('Cam-View', 1) < 1:
                        return redirect ('/view-alert/')
                        break
        else:
            messages.error(request, 'Communication Failed!')
            return redirect ('/view-alert/')
              
    else:
        return render(request, 'error.html')




def viewsite (request):
    if request.session.get('role') == 'User':
        site_v = models.sites.objects.filter(CUSTID=request.session.get('CUS_id'))
        return render (request, 'UDash/viewsite.html',{'site_view_key':site_v})
    return render (request, 'error.html')


def siteinfoU (request, id):
    if request.session.get('role') == 'User':
        site_v = models.sites.objects.get(id=id)
        return render (request, 'UDash/siteinfo.html',{'site_view_key':site_v})                                                                         #this page will let you view all the added sites of your company 
    return render (request, 'error.html')


def sendcmd (request):
    if request.session.get('role') == 'User':
        site_list = models.sites.objects.all().filter(CUSTID=request.session.get('CUS_id'))
        storage = messages.get_messages(request)
        return render (request, 'UDash/sendcommand.html',{'site_list_key':site_list, 'message':storage})
    return render (request, 'error.html')


def pingcheckU(request, id):
    ip_info = models.sites.objects.get(id=id)
    router_check = os.system("ping -c 1 " + ip_info.Router_IP)
    panel_check = os.system("ping -c 1 " + ip_info.Panel_IP)
    if router_check == 0 and panel_check == 0:
        messages.success(request, 'Site Online!')
    elif router_check == 0 and panel_check != 0:
        messages.warning(request, 'Panel is Offline!')
    else:
        messages.error(request, 'Site Offline!')
    return redirect ('/send-cmd/')


def sncmdU (request, Panel_ID):
    if request.method == "POST":
        cmd = request.POST['cmd']
        zone = request.POST['zone']
        site_in = models.sites.objects.get(Panel_ID=Panel_ID)
        global encmsg
        now = datetime.now()
        today = date.today()
        d1 = today.strftime("%m-%d-%Y")
        current_time = now.strftime("%H:%M:%S")
        time_span="_"+current_time+","+d1
            
        panel = Panel_ID
        panel_ip = site_in.Panel_IP
        print(panel_ip)
        panel_model = site_in.Panel_Model
            
        crc_allarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|A]'
        crc_disarm='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|D]'
        crc_peri='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|004|P]'
        crc_siON='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|1]'
        crc_siOFF='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|002|0]'
        crc_reset='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|000]'
        crc_bypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|1]'
        crc_unbypass='7235005D"SIA-DCS"0001R000001L000000#'+panel+'[#'+panel+'|NYY005][N|003|'+zone+'|0]'

        if cmd == "All Arm" and panel_model == "rass_8zone":
            msg ='\n'+crc_allarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Periarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_peri+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Disarm" and panel_model == "rass_8zone":
            msg ='\n'+crc_disarm+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Siren On" and panel_model == "rass_8zone":
            msg ='\n'+crc_siON+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Siren Off" and panel_model == "rass_8zone":
            msg ='\n'+crc_siOFF+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Reset" and panel_model == "rass_8zone":
            msg ='\n'+crc_reset+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Bypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_bypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
        elif cmd == "Unbypass" and panel_model == "rass_8zone":
            msg ='\n'+crc_unbypass+time_span+'\r'
            encmsg=msg.encode()
            print(encmsg)
            
            response = os.system("ping -c 1 " + panel_ip)
            if response == 0:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                sock.connect((panel_ip, 6500))

                sock.send(encmsg)   

                fromserver=sock.recv(4096)

                res = fromserver.decode("utf-8")
                print(res)
                ack=res[10:13]
                if ack=="ACK":
                    messages.success(request, 'Command Sent Successfully!')
                else:
                    messages.error(request, 'Communication Failed!')
                sock.close()
            else:
                messages.error(request, 'Communication Failed!')
            return redirect ('/send-cmd/')
    return redirect ('/send-cmd/')




def logout (request):                                                                                            #logout funtion
    request.session.flush()

    return redirect ('/CMS-SV/')



#createadmin.html CRUD funtions

def addadm (request):                                                                                #def to add admin in the database
    if request.method == "POST":

        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        P_name=request.POST['adm_passwd']
        R_name=request.POST['role']
        R_name="Aadmin"
        RID_name=request.POST['role_id']
        MXS_name=request.POST['max_site']

        ad_adm_obj = models.user_info(Role=R_name,admin_id=RID_name,f_name=F_name,l_name=L_name,user_name=U_name,user_pwd=P_name,max_site=MXS_name)
        ad_adm_obj.save()

    if request.session.get('role') == 'Sadmin':
        return redirect ('/create-User/')
    else:
        return render (request, 'error.html')


def edtadm (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_adm_edt_obj = models.user_info.objects.get(id=id)

    if request.session.get('role') == 'Sadmin':
        return render (request, 'SAMDash/edtadm.html',{'adm_edt_key':ad_adm_edt_obj})
    else:
        return render (request, 'error.html')


def updtadm (request, id):                                                                           #def to update data of admin in the database. 

    if request.method=="POST":
        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        P_name=request.POST['adm_passwd']
        MXS_name=request.POST['max_site']
        status=request.POST['status']

        updt_adm_obj = models.user_info.objects.filter(id=id).update(f_name=F_name,l_name=L_name,user_name=U_name,user_pwd=P_name,max_site=MXS_name,status=status)

    return redirect ('/create-User/')


def dltadm (request, id):                                                                            # def to delete data of the admin from the database.
    del_adm_obj = models.user_info.objects.get(id=id)

    del_adm_obj.delete()

    return redirect ('/create-User/')





#createnoc.html CRUD Operations 

def addnoc (request):                                                                                #def to add noc user in the database
    if request.method == "POST":

        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        P_name=request.POST['adm_passwd']
        R_name=request.POST['role']
        R_name="NOCuser"
        RID_name=request.session.get('Admid')

        ad_noc_obj = models.user_info(Role=R_name,admin_id=RID_name,f_name=F_name,l_name=L_name,user_name=U_name,user_pwd=P_name)
        ad_noc_obj.save()

    if request.session.get('role') == 'Aadmin':
        return redirect ('/create-noc/')
    else:
        return render (request, 'error.html')



def edtnoc (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_noc_edt_obj = models.user_info.objects.get(id=id)

    if request.session.get('role') == 'Aadmin':
        return render (request, 'AMDash/edtnoc.html',{'noc_edt_key':ad_noc_edt_obj})
    else:
        return render (request, 'error.html')



def updtnoc (request, id):                                                                           #def to update data of noc user in the database. 

    if request.method=="POST":
        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        P_name=request.POST['adm_passwd']

        updt_noc_obj = models.user_info.objects.filter(id=id).update(f_name=F_name,l_name=L_name,user_name=U_name,user_pwd=P_name)

    return redirect ('/create-noc/')



def delnoc (request, id):                                                                            # def to delete data of the noc from the database.
    del_noc_obj = models.user_info.objects.get(id=id)

    del_noc_obj.delete()

    return redirect ('/create-noc/')






#CRUD Of Customer
def addcustomer (request):                                                                                #def to add customer user in the database
    if request.method == "POST":

        C_name=request.POST['customer_name']
        C_id=request.POST['customer_id']
        adm_id=request.session.get('Admid')
        adm_name=request.session.get('admname')
        ad_cus_obj = models.customer_info(Customer_name=C_name,Customer_id=C_id,Admin_id=adm_id,Admin_name=adm_name)
        ad_cus_obj.save()

    if request.session.get('role') == 'Aadmin':
        return redirect ('/create-customer/')
    else:
        return render (request, 'error.html')


def edtcustomer(request, id):
    try:
        obj = models.customer_info.objects.get(id=id)
        return render(request, 'AMDash/edtcustomer.html',
                      {'customer_edt_key': obj})
    except models.customer_info.DoesNotExist:
        return HttpResponse("Customer with this ID does not exist")
    except Exception as e:
        return HttpResponse(f"Error: {str(e)}")

# def edtcustomer (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
#     ad_cus_edt_obj = models.customer_info.objects.get(id=id)

#     # if request.session.get('role') == 'Aadmin':
#     return render (request, 'AMDash/edtcustomer.html',{'customer_edt_key':ad_cus_edt_obj})
#     # else:
#     #     return render (request, 'error.html')


def updtcustomer (request, id):                                                                           #def to update data of customer in the database. 

    if request.method=="POST":
        Customer_name=request.POST['customer_name']
        print("cust iddd ", id)
        updt_customer_obj = models.customer_info.objects.filter(id=id).update(Customer_name=Customer_name)
        updt_sites_obj = models.sites.objects.filter(CUSTID=id).update(CUST_NAME=Customer_name)
        print("Rows Updated:", updt_sites_obj)
        
    return redirect ('/create-customer/')

def updtcustomer(request, id):

    if request.method == "POST":

        Customer_name = request.POST['customer_name']

        print("cust iddd ", id)

        # Get actual customer object
        customer_obj = models.customer_info.objects.get(id=id)

        # Get real Customer_id (C001, C002, etc.)
        cust_code = customer_obj.Customer_id.strip()

        # Update customer_info table
        customer_obj.Customer_name = Customer_name
        customer_obj.save()

        # Update sites table using Customer_id
        updt_sites_obj = models.sites.objects.filter(
            CUSTID=cust_code
        ).update(
            CUST_NAME=Customer_name
        )

        print("Customer Code:", cust_code)
        print("Rows Updated:", updt_sites_obj)

    return redirect('/create-customer/')

    

def delcustomer (request, id):                                                                            # def to delete data of the noc from the database.
    del_cust_obj = models.customer_info.objects.get(id=id)

    del_cust_obj.delete()

    return redirect ('/create-customer/')





#CRUD of Super User and User

def adduser (request):                                                                                #def to add customer user in the database
    if request.method == "POST":

        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        U_pwd=request.POST['u_passwd']
        U_role=request.POST['role']
        U_cust_id=request.POST['cust_id']
        adm_id=request.session.get('Admid')
        ad_usr_obj = models.user_info(Role=U_role,admin_id=adm_id,customer_id=U_cust_id,f_name=F_name,l_name=L_name,user_name=U_name,user_pwd=U_pwd)
        ad_usr_obj.save()
        

    if request.session.get('role') == 'Aadmin':
        return redirect ('/create-customer/')
    else:
        return render (request, 'error.html')


def edtuser (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_usr_edt_obj = models.user_info.objects.get(id=id)

    if request.session.get('role') == 'Aadmin':
        return render (request, 'AMDash/edtusr.html',{'usr_edt_key':ad_usr_edt_obj})
    else:
        return render (request, 'error.html')

    

def updtuser (request, id):                                                                           #def to update data of customer in the database. 

    if request.method=="POST":
        F_name=request.POST['first_name']
        L_name=request.POST['last_name']
        U_name=request.POST['user_name']
        P_name=request.POST['u_passwd']
        R_name=request.POST['role']
        status=request.POST['status']
       
        updt_usr_obj = models.user_info.objects.filter(id=id).update(f_name=F_name, l_name=L_name, user_name=U_name, user_pwd=P_name, Role=R_name, status=status)

    return redirect ('/create-customer/')



def deluser (request, id):                                                                            # def to delete data of the noc from the database.
    del_usr_obj = models.user_info.objects.get(id=id)

    del_usr_obj.delete()

    return redirect ('/create-customer/')



#def zone_8_6500_server (request):

#    destination = ('127.0.0.1', 6500)
#    DEVICE_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
##    DEVICE_SOCKET.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
##    try:
#        result_of_check = DEVICE_SOCKET.connect_ex(destination)
#        print(result_of_check)
#    except (BrokenPipeError, OSError) as e:
#        print("Some Error occured! 127.0.0.1")
    

#    if result_of_check ==0:
#    	fake1=[{'t1':'t1','t2':'t2'},{'t3':'t3','t4':'t4'}]
#    	return JsonResponse({'fake1':fake1})
        
#    else:
#        def echoer(conn):
#            while True:
#                print(conn)
#                encoding='utf-8'
#                acktext='"ACK"'
#                naktext1='"NAK"'
#                naktext2="R0L0A0[]"
#                lf="<LF>"
#                cr="<CR>"
#                receivedData = yield conn.recv(1024)
#                print (receivedData)
#                print(len(receivedData))
#                if not receivedData:
#                    break
#                if len(receivedData) == 63:
#                    rec=receivedData.decode(encoding)
#                    ackcode=rec[15:40]+"[]"
#                    print("ackcode is :"+ackcode)
#                    naksq=ackcode[0:4]
#                    print("naksq is :"+naksq)
#                    now = datetime.now()
#                    today = date.today()
#                    d1 = today.strftime("%m-%d-%Y")
#                    current_time = now.strftime("%H:%M:%S")
#                    naktime="_"+current_time+","+d1
#                    crcn='8C480020'
#                    ackmsg='\n'+crcn+acktext+ackcode+'\r'
#                    ackmsgenc=ackmsg.encode()
#                    print(ackmsgenc)
#                    print(len(ackmsg))
#                    yield conn.sendall(ackmsgenc)
                    
#                elif len(receivedData) == 103:
#                    rec=receivedData.decode(encoding)
#                    panelid=rec[45:51]
#                    print("Panel id is :" + panelid)
#                    alert_code=rec[52:58]
#                    print("alert code is :" + alert_code)
#                    a_gen_time=rec[62:81]
#                    print("Generation Time :" + a_gen_time)
#                    ackcode=rec[18:43]+"[]"
#                    time_span=rec[83:102]
#                    print("ackcode is :"+ackcode)
#                    crca='8C480020'
#                    ackmsg='\n'+crca+acktext+ackcode+'\r' 
#                    ackmsgenc=ackmsg.encode()
#                    print(ackmsgenc)
#                    print(len(ackmsg))
#                    panel_id_check = models.sites.objects.all()
##                    alert_info_check = models.RASS_zone_8.objects.all()
 #                   for i in panel_id_check:
#                        if i.Panel_ID == panelid:
#                            site_info = models.sites.objects.get(Panel_ID=panelid)
#                            if site_info:                
#                                if site_info.Panel_ID == panelid:
#                                    for j in alert_info_check:
#                                        if j.Alert_code == alert_code:
##                                            d = date.today()
#                                            gen_d = d.strftime("%Y-%m-%d")
##                                            m = date.today()
#                                            gen_m = m.strftime("%B")
#                                            y = date.today()
#                                            gen_y = y.strftime("%Y")
#                                            alert_info = models.RASS_zone_8.objects.get(Alert_code=alert_code)
#                                            add_alert = models.rass_alerts(ADMID_alert=site_info.ADMID,CUSTID_alert=site_info.CUSTID,Panel_id=panelid,site_name=site_info.Site_Name,alert_name=alert_info.Alert_name,alert_gen_DandT=a_gen_time,alert_rec_DandT=time_span,dvr_ip=site_info.DVR_IP,Gen_date=gen_d,Gen_month=gen_m,Gen_year=gen_y)
#                                            add_alert.save()
#                                            yield conn.sendall(ackmsgenc)
#                                        else:
#                                            yield conn.sendall(ackmsgenc)
#                                else:
#                                    yield conn.sendall(ackmsgenc)
#                            else:
#                                yield conn.sendall(ackmsgenc)
#                        else:
#                            yield conn.sendall(ackmsgenc)
    
        # Create a socket
#        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Ensure that you can restart your server quickly when it terminates
#        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Set the client socket's TCP "well-known port" number
#        well_known_port = 6500
        
#       sock.bind(('', well_known_port))

        # Set the number of clients waiting for connection that can be queued
#       sock.listen(1000)

#        print("Listening to port:",well_known_port)

        # loop waiting for connections (terminate with Ctrl-C)
        #try:
#        while 1:
#            newSocket, address = sock.accept()
#            print ("Connected from", address)
                # loop serving the new client
#           while 1:
#                encoding='utf-8'
#                acktext='"ACK"'
#                naktext1='"NAK"'
#                naktext2="R0L0A0[]"
#                lf="<LF>"
#               cr="<CR>"
#               receivedData = newSocket.recv(1024)
#                print(receivedData)
#                print(len(receivedData))
#                if len(receivedData) == 63:
#                   rec=receivedData.decode(encoding)
                        #print("rec is :"+rec)

#                    ackcode=rec[15:40]+"[]"
                        #print("ackcode is :"+ackcode)

#                    naksq=ackcode[0:4]
                        #print("naksq is :"+naksq)

#                    naktime=rec[42:62]
                        #print("NAK time is:"+naktime)

#                    crcn='A0E00020'
                        #print("CRC is :"+crcn)

                        #print("ACK will be :"+acktext)

#                    ackmsg='\n'+crcn+acktext+ackcode+'\r'
                        
#                    nakmsg='\n'+crcn+naktext1+naksq+naktext2+naktime
#                    nakmsgenc=nakmsg.encode()
                        #print(nakmsgenc)

                        #newSocket.send(nakmsgenc)
#                    ackmsgenc=ackmsg.encode()
#                    print(ackmsgenc)
#                    try:
#                        newSocket.send(ackmsgenc)
#                    except (BrokenPipeError, OSError) as e:
#                        newSocket.close()
#                        print ("Disconnected from", address)
#                        sock.close()
#                        return redirect ('/start-server/')

#                elif len(receivedData) == 103:
#                   rec=receivedData.decode(encoding)
                        #print("rec is :"+rec)

#                    ackcode=rec[18:43]+"[]"
                        #print("ackcode is :"+ackcode)
#                    panelid=rec[45:51]
#                    alert_code=rec[52:58]
#                    a_gen_time=rec[62:81]
#                    time_span=rec[83:102]
                        #naksq=ackcode[0:4]
                        #print("naksq is :"+naksq)
                        #naktime=rec[82:103]
                        #print("NAK time is:"+naktime)
#                    crca='A0E00020'
                        #print("CRC is :"+crca)
                        #print("ACK will be :"+acktext)
#                   ackmsg='\n'+crca+acktext+ackcode+'\r'
                        #nakmsg='\n'+crca+naktext1+naksq+naktext2+naktime
                        #nakmsgenc=nakmsg.encode()
                        #print(nakmsgenc)
                        #newSocket.send(nakmsgenc)
#                    panel_id_check = models.sites.objects.all()
#                   alert_info_check = models.RASS_zone_8.objects.all()
#                    ackmsgenc=ackmsg.encode()
#                    for i in panel_id_check:
#                        if i.Panel_ID == panelid:
#                            site_info = models.sites.objects.get(Panel_ID=panelid)
#                            if site_info:                
#                                if site_info.Panel_ID == panelid:
#                                    for j in alert_info_check:
#                                        if j.Alert_code == alert_code:
#                                            d = date.today()
#                                            gen_d = d.strftime("%Y-%m-%d")
#                                            m = date.today()
#                                            gen_m = m.strftime("%B")
#                                            y = date.today()
#                                            gen_y = y.strftime("%Y")
#                                            alert_info = models.RASS_zone_8.objects.get(Alert_code=alert_code)
#                                            add_alert = models.rass_alerts(ADMID_alert=site_info.ADMID,CUSTID_alert=site_info.CUSTID,Panel_id=panelid,site_name=site_info.Site_Name,alert_name=alert_info.Alert_name,alert_gen_DandT=a_gen_time,alert_rec_DandT=time_span,dvr_ip=site_info.DVR_IP,Gen_date=gen_d,Gen_month=gen_m,Gen_year=gen_y)
#                                            add_alert.save()
#                                            try:
#                                                newSocket.send(ackmsgenc)
#                                            except (BrokenPipeError, OSError) as e:
#                                                newSocket.close()
#                                                print ("Disconnected from", address)
#                                                sock.close()
#                                                return redirect ('/start-server/')    
#                                            break
#                                        else:
#                                            try:    #print(ackmsgenc)
#                                                newSocket.send(ackmsgenc)
#                                            except (BrokenPipeError, OSError) as e:
#                                                newSocket.close()
#                                                print ("Disconnected from", address)  
#                                                sock.close()
#                                                return redirect ('/start-server/')  
#                                else:
#                                    try:    #print(ackmsgenc)
#                                        newSocket.send(ackmsgenc)
#                                    except (BrokenPipeError, OSError) as e:
#                                        newSocket.close()
#                                        print ("Disconnected from", address)
#                                        sock.close()
#                                        return redirect ('/start-server/')
#                            else:
#                                try:    #print(ackmsgenc)
#                                    newSocket.send(ackmsgenc)
#                                except (BrokenPipeError, OSError) as e:
#                                    newSocket.close()
#                                    print ("Disconnected from", address)   
#                                    sock.close()
#                                   return redirect ('/start-server/')
#                        else:
#                            try:    #print(ackmsgenc)
#                                newSocket.send(ackmsgenc)
#                            except (BrokenPipeError, OSError) as e:
#                                newSocket.close()
#                               print ("Disconnected from", address) 
#                                sock.close()
#                                return redirect ('/start-server/')

#                if not receivedData: break
                    # Echo back the same data you just received
                    #newSocket.send(receivedData)
#            newSocket.close()
#            print ("Disconnected from", address)  
            
#            return redirect ('/start-server/') 
        #finally:
            #sock.close()
        



def zone_34_6550_server (request):


    # Create a socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Ensure that you can restart your server quickly when it terminates
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # Set the client socket's TCP "well-known port" number
    well_known_port = 6550
    sock.bind(('', well_known_port))

    # Set the number of clients waiting for connection that can be queued
    sock.listen(1000)

    print("Listening to port:",well_known_port)

    # loop waiting for connections (terminate with Ctrl-C)
    try:
        while 1:
            newSocket, address = sock.accept(  )
            print ("Connected from", address)
            # loop serving the new client
            while 1:
                encoding='utf-8'
                acktext='"ACK"'
                naktext1='"NAK"'
                naktext2="R0L0A0[]"
                lf="<LF>"
                cr="<CR>"
                receivedData = newSocket.recv(1024)
                print("\n")
                print(receivedData)
                print(len(receivedData))
                if len(receivedData) == 80:
                    rec=receivedData.decode(encoding)
                    #print("rec is :"+rec)

                    ackcode=rec[18:43]+"[]"
                    #print("ackcode is :"+ackcode)

                    #naksq=ackcode[0:4]
                    #print("naksq is :"+naksq)

                    #naktime=rec[82:103]
                    #print("NAK time is:"+naktime)

                    crca='A0E00020'
                    #print("CRC is :"+crca)

                    #print("ACK will be :"+acktext)

                    ackmsg='\n'+crca+acktext+ackcode+'\r'
                    
                    #nakmsg='\n'+crca+naktext1+naksq+naktext2+naktime
                    #nakmsgenc=nakmsg.encode()
                    #print(nakmsgenc)
                    
                    #newSocket.send(nakmsgenc)
                    ackmsgenc=ackmsg.encode()
                    print(ackmsgenc)
                    newSocket.send(ackmsgenc)


                elif len(receivedData) == 98:
                    rec=receivedData.decode(encoding)
                    #print("rec is :"+rec)

                    ackcode=rec[15:40]+"[]"
                    #print("ackcode is :"+ackcode)

                    #naksq=ackcode[0:4]
                    #print("naksq is :"+naksq)

                    #naktime=rec[42:62]
                    #print("NAK time is:"+naktime)

                    crcn='A0E00020'
                    #print("CRC is :"+crcn)

                    #print("ACK will be :"+acktext)

                    ackmsg='\n'+crcn+acktext+ackcode+'\r'
                    
                    #nakmsg='\n'+crcn+naktext1+naksq+naktext2+naktime
                    #nakmsgenc=nakmsg.encode()
                    #print(nakmsgenc)

                    #newSocket.send(nakmsgenc)
                    ackmsgenc=ackmsg.encode()
                    print(ackmsgenc)
                    newSocket.send(ackmsgenc)

                elif len(receivedData) == 103:
                    rec=receivedData.decode(encoding)
                    #print("rec is :"+rec)

                    ackcode=rec[18:43]+"[]"
                    #print("ackcode is :"+ackcode)

                    #naksq=ackcode[0:4]
                    #print("naksq is :"+naksq)

                    #naktime=rec[82:103]
                    #print("NAK time is:"+naktime)

                    crca='A0E00020'
                    #print("CRC is :"+crca)

                    #print("ACK will be :"+acktext)

                    ackmsg='\n'+crca+acktext+ackcode+'\r'
                    
                    #nakmsg='\n'+crca+naktext1+naksq+naktext2+naktime
                    #nakmsgenc=nakmsg.encode()
                    #print(nakmsgenc)
                    
                    #newSocket.send(nakmsgenc)
                    ackmsgenc=ackmsg.encode()
                    print(ackmsgenc)
                    newSocket.send(ackmsgenc)

                
                


                if not receivedData: break
                # Echo back the same data you just received
                #newSocket.send(receivedData)
            newSocket.close(  )
            print ("Disconnected from", address)
    finally:
        sock.close(  )
        


#adding Site 
def addsite (request):
    max_site = models.user_info.objects.filter(admin_id=request.session.get('Admid'))
    site_assigned = models.sites.objects.filter(ADMID=request.session.get('Admid')).count()
    for i in max_site:
        if i.max_site != None:
            
            if site_assigned < int(i.max_site):

                if request.method == "POST":

                    cust_id=request.POST['cust_id']
                    phase=request.POST['phase']
                    site_type=request.POST['site_type']
                    b_name=request.POST['b_name']
                    site_name=request.POST['site_name']
                    a_id_1=request.POST['a_id_1']
                    a_id_2=request.POST['a_id_2']
                    a_id_3=request.POST['a_id_3']
                    a_id_4=request.POST['a_id_4']
                    site_address=request.POST['site_address']
                    site_state=request.POST['site_state']
                    site_city=request.POST['site_city']
                    install_date=request.POST['install_date']
                    site_image_date=request.POST['site_image_date']
                    live_date=request.POST['live_date']
                    router_model=request.POST['router_model']
                    router_ip=request.POST['router_ip']
                    router_sim_comp=request.POST['router_sim_comp']
                    router_sim_no=request.POST['router_sim_no']
                    router_sim_m_no=request.POST['router_sim_m_no']
                    panel_model=request.POST['panel_model']
                    panel_id=request.POST['panel_id']
                    panel_ip=request.POST['panel_ip']
                    panel_s_no=request.POST['panel_s_no']
                    panel_board_no=request.POST['panel_board_no']
                    panel_rabbo_no=request.POST['panel_rabbo_no']
                    panel_dialer_no=request.POST['panel_dialer_no']
                    dialer_sim_comp=request.POST['dialer_sim_comp']
                    dialer_sim_no=request.POST['dialer_sim_no']
                    dialer_sim_m_no=request.POST['dialer_sim_m_no']
                    dvr_brand=request.POST['dvr_brand']
                    dvr_model=request.POST['dvr_model']
                    dvr_ip=request.POST['dvr_ip']
                    dvr_username=request.POST['dvr_username']
                    dvr_password=request.POST['dvr_password']
                    adm_id=request.session.get('Admid')
                    adm_name=request.session.get('admname')
                    sur_no =request.POST['sur_no']
                    bm_no =request.POST['bm_no']
                    polic_no =request.POST['local_no']
                    sec_no =request.POST['sec_no']
                    alert_no =request.POST['alert_no']
                    no_of_zones =request.POST['no_of_zones']
                    # sms_alerts =request.POST['sms_alerts']
                    print("sms alertsttstst ", request.POST.get('sms_alerts'))
                    sms_alerts =request.POST['sms_alerts'] == "on"
                    cust_name= models.customer_info.objects.filter(Customer_id=cust_id).values_list('Customer_name')
                    ad_site_obj = models.sites(ADMID=adm_id,ADM_NAME=adm_name,CUSTID=cust_id,CUST_NAME=cust_name,Phase=phase,Site_Type=site_type,Bank_NBFC_Name=b_name,Site_Name=site_name,ATMID_1=a_id_1,ATMID_2=a_id_2,ATMID_3=a_id_3,ATMID_4=a_id_4,Site_State=site_state,Site_City=site_city,Site_Address=site_address,Site_installation_date=install_date,Site_image_date=site_image_date,Site_live_date=live_date,Router_Model=router_model,Router_IP=router_ip,Router_SIM_Company=router_sim_comp,Router_SIM_No=router_sim_no,Router_Mobile_No=router_sim_m_no,Panel_Model=panel_model,Panel_ID=panel_id,Panel_IP=panel_ip,Panel_S_No=panel_s_no,Panel_Board_No=panel_board_no,Panel_Rabbo_No=panel_rabbo_no,Panel_Dialer_No=panel_dialer_no,Dialer_SIM_Company=dialer_sim_comp,Dialer_SIM_No=dialer_sim_no,Dialer_Mobile_No=dialer_sim_m_no,DVR_Brand=dvr_brand,DVR_Model=dvr_model,DVR_IP=dvr_ip,DVR_username=dvr_username,DVR_password=dvr_password,Surveillance_no=sur_no,BM_no=bm_no,Local_Police_Station_no=polic_no,Guard_no=sec_no,Alert_no=alert_no,No_of_zones=no_of_zones,Sms_alerts=sms_alerts)
                    ad_site_obj.save()
                    create_missing_zones(ad_site_obj)
                    

                if request.session.get('role') == 'Aadmin':
                    return redirect ('/sites/')
                else:
                    return render (request, 'error.html')
            else:
                messages.error(request, 'Limit Exceeded!')
                return redirect ('/sites/')





def edsite (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_site_edt_obj = models.sites.objects.get(id=id)

    if request.session.get('role') == 'Aadmin':
        return render (request, 'AMDash/edtsite.html',{'site_edt_key':ad_site_edt_obj})
    else:
        return render (request, 'error.html')




def readsite (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_site_edt_obj = models.sites.objects.get(id=id)

    if request.session.get('role') == 'Aadmin':
        return render (request, 'AMDash/readsite.html',{'site_edt_key':ad_site_edt_obj})
    else:
        return render (request, 'error.html')




def updtsite (request, id):                                                                           #def to update data of site in the database. 

    if request.method=="POST":

        cust_id=request.POST['cust_id']
        phase=request.POST['phase']
        site_type=request.POST['site_type']
        b_name=request.POST['b_name']
        site_name=request.POST['site_name']
        a_id_1=request.POST['a_id_1']
        a_id_2=request.POST['a_id_2']
        a_id_3=request.POST['a_id_3']
        a_id_4=request.POST['a_id_4']
        site_address=request.POST['site_address']
        site_state=request.POST['site_state']
        site_city=request.POST['site_city']
        install_date=request.POST['install_date']
        site_image_date=request.POST['site_image_date']
        live_date=request.POST['live_date']
        router_model=request.POST['router_model']
        router_ip=request.POST['router_ip']
        router_sim_comp=request.POST['router_sim_comp']
        router_sim_no=request.POST['router_sim_no']
        router_sim_m_no=request.POST['router_sim_m_no']
        panel_model=request.POST['panel_model']
        panel_id=request.POST['panel_id']
        panel_ip=request.POST['panel_ip']
        panel_s_no=request.POST['panel_s_no']
        panel_board_no=request.POST['panel_board_no']
        panel_rabbo_no=request.POST['panel_rabbo_no']
        panel_dialer_no=request.POST['panel_dialer_no']
        dialer_sim_comp=request.POST['dialer_sim_comp']
        dialer_sim_no=request.POST['dialer_sim_no']
        dialer_sim_m_no=request.POST['dialer_sim_m_no']
        dvr_brand=request.POST['dvr_brand']
        dvr_model=request.POST['dvr_model']
        dvr_ip=request.POST['dvr_ip']
        dvr_username=request.POST['dvr_username']
        dvr_password=request.POST['dvr_password']
        adm_id=request.session.get('Admid')
        adm_name=request.session.get('admname')
        cust_name= request.POST['cust_name']
        sur_no =request.POST['sur_no']
        bm_no =request.POST['bm_no']
        polic_no =request.POST['local_no']
        sec_no =request.POST['sec_no']
        print("sms alertsttstst ", request.POST.get('sms_alerts'))
        print("sms alert noo ", request.POST.get('alert_no'))
        alert_no =request.POST['alert_no']
        sms_alerts =request.POST['sms_alerts'] == "on"
        no_of_zones = request.POST['no_of_zones']
        # sms_alerts = True if request.POST.get('sms_alerts') else False
        updt_site_obj = models.sites.objects.filter(id=id).update(ADMID=adm_id,ADM_NAME=adm_name,CUSTID=cust_id,CUST_NAME=cust_name,Phase=phase,Site_Type=site_type,Bank_NBFC_Name=b_name,Site_Name=site_name,ATMID_1=a_id_1,ATMID_2=a_id_2,ATMID_3=a_id_3,ATMID_4=a_id_4,Site_State=site_state,Site_City=site_city,Site_Address=site_address,Site_installation_date=install_date,Site_image_date=site_image_date,Site_live_date=live_date,Router_Model=router_model,Router_IP=router_ip,Router_SIM_Company=router_sim_comp,Router_SIM_No=router_sim_no,Router_Mobile_No=router_sim_m_no,Panel_Model=panel_model,Panel_ID=panel_id,Panel_IP=panel_ip,Panel_S_No=panel_s_no,Panel_Board_No=panel_board_no,Panel_Rabbo_No=panel_rabbo_no,Panel_Dialer_No=panel_dialer_no,Dialer_SIM_Company=dialer_sim_comp,Dialer_SIM_No=dialer_sim_no,Dialer_Mobile_No=dialer_sim_m_no,DVR_Brand=dvr_brand,DVR_Model=dvr_model,DVR_IP=dvr_ip,DVR_username=dvr_username,DVR_password=dvr_password,Surveillance_no=sur_no,BM_no=bm_no,Local_Police_Station_no=polic_no,Guard_no=sec_no,Alert_no=alert_no,No_of_zones=no_of_zones,Sms_alerts=sms_alerts)
        site_obj = models.sites.objects.get(id=id)
        create_missing_zones(site_obj)
    if request.session.get('role') == 'Aadmin':
        return redirect ('/sites/')
    else:
        return render (request, 'error.html')


def create_missing_zones(site):
    total_zones = int(site.No_of_zones) if site.No_of_zones else 16  # fallback

    for zone in range(1, total_zones + 1):
        zone_status.objects.get_or_create(
            Panel_id=site.Panel_ID,
            Zone_no=zone,
            defaults={
                "status": "disabled",
                "updated_at": timezone.now()
            }
        )

    # also ensure periarmed zone exists
    zone_status.objects.get_or_create(
        Panel_id=site.Panel_ID,
        Zone_no=1000,
        defaults={
            "status": "disabled",
            "updated_at": timezone.now()
        }
    )

def dltsite (request, id):                                                                               # def to delete data of the site from the database.
    del_site_obj = models.sites.objects.get(id=id)

    del_site_obj.delete()

    return redirect ('/sites/')



    

def test (request):
    if request.session.get('role') == 'Aadmin':                                    #redirecting to testing page
        panel_list = models.sites.objects.filter(ADMID=request.session.get('Admid'))
        test_site_list = models.testing_sites.objects.filter(ADMID=request.session.get('Admid'))
        return render (request, 'AMDash/testing.html',{'panel_lists':panel_list,'test_site_list':test_site_list})
    return render (request, 'error.html')



def addtestsite (request):
    if request.method=="POST":
        panel_id=request.POST['panel_id']
        phase=request.POST['phase']
        test_site_info = models.sites.objects.get(Panel_ID=panel_id)
        ad_test_site_obj = models.testing_sites(ADMID=test_site_info.ADMID,ADM_NAME=test_site_info.ADM_NAME,CUSTID=test_site_info.CUSTID,CUST_NAME=test_site_info.CUST_NAME,panel_id=panel_id,phase=phase,site_name=test_site_info.Site_Name)
        ad_test_site_obj.save()
        return redirect ('/test/')

def deltsite (request, id):
    del_t_site_obj = models.testing_sites.objects.get(id=id)
    del_t_site_obj.delete()
    return redirect ('/test/')


def livetest (request, panel_id):
    if request.session.get('role') == 'Aadmin':
        request.session['test-panel']=panel_id
        test_item_list = models.testing_item.objects.filter(panel_id=panel_id)
        return render (request, 'AMDash/livetest.html', {'test_item_list':test_item_list})
    return render (request, 'error.html')

def additem (request):
    if request.method=="POST":
        item_name=request.POST['item_name']
        location=request.POST['location']
        quantity=request.POST['quantity']
        status=request.POST['status']
        site_info=models.testing_sites.objects.get(panel_id=request.session.get('test-panel'))
        if len(request.FILES) !=0:
            image=request.FILES['image']
        
            ad_test_item_obj = models.testing_item(ADMID=site_info.ADMID,ADM_NAME=site_info.ADM_NAME,CUSTID=site_info.CUSTID,CUST_NAME=site_info.CUST_NAME,panel_id=request.session.get('test-panel'),item_name=item_name,item_location=location,item_quantity=quantity,testing_status=status,testing_image=image)
            ad_test_item_obj.save()
        return redirect ('/live-test/'+request.session.get('test-panel'))



def delitem (request, id):
    del_item_obj = models.testing_item.objects.get(id=id)
    del_item_obj.delete()
    return redirect ('/live-test/'+request.session.get('test-panel'))



def updateitem (request, id):
    if request.method=="POST":
        item_name=request.POST['item_name']
        print(item_name)
        location=request.POST['item_location']
        quantity=request.POST['item_quantity']
        status=request.POST['testing_status']
        updt_item_obj = models.testing_item.objects.filter(id=id).update(item_name=item_name,item_location=location,item_quantity=quantity,testing_status=status)
    if request.session.get('role') == 'Aadmin':
        return redirect ('/live-test/'+request.session.get('test-panel'))
    else:
        return render (request, 'error.html')


def edtitem (request, id):                                                                            #def to show (READ OPERATION)select table details to edit. 
    
    ad_item_edt_obj = models.testing_item.objects.get(id=id)

    if request.session.get('role') == 'Aadmin':
        return render (request, 'AMDash/edtitem.html',{'item_edt_key':ad_item_edt_obj})
    else:
        return render (request, 'error.html')


# add views in order to create rass_alerts notifications
def Header (request):
    return render (request,'header.html')

def alertNotify(request):
    alert_notify = list(models.alerts_notify.objects.order_by('-id')[:5].values())
    return JsonResponse(alert_notify, safe=False)

def alertsdata (request):
    if request.session.get('role') == 'Aadmin':                                    #this page will make you choose a customer, then once you click on the customer, you will redirected to it alerts page.                    
        alt_views = models.alerts_notify.objects.all().order_by('-id')
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        paginator = Paginator(alt_views, 100) 
        page_number = int(page_count)
        alt_view = paginator.get_page(page_number)    
        return render (request, 'AMDash/allalerts.html',{'alt_view':alt_view})  
    return render (request, 'error.html')

def alertsdatapage (request):
    if request.session.get('role') == 'Aadmin':                                    #this page will make you choose a customer, then once you click on the customer, you will redirected to it alerts page.                    
        alt_views = models.alerts_notify.objects.all().order_by('-id')
        page_count = request.META.get('HTTP_X_PAGE_COUNT')
        if page_count is None:
            page_count = 1
        paginator = Paginator(alt_views, 100) 
        page_number = int(page_count)
        alt_view = paginator.get_page(page_number) 
        has_next_page = alt_view.has_next()
        serialized_alerts = serializers.serialize('json', alt_view)
        # response = JsonResponse(serialized_alerts, safe=False)
        alert_data = [model_to_dict(alert) for alert in alt_view]
        print("lengthof data alert",len(alert_data))
        if not has_next_page and page_number != int(1):
            print('response is this')
            return HttpResponse()
        else:
            #return JsonResponse(serialized_alerts,safe=False)   
            return JsonResponse({'alerts': alert_data})  
       
    return render (request, 'error.html')

# added api to insert data into rass_alert duplicate model
def addNotifyAlert (request,id):
    alert_data = models.rass_alerts.objects.filter(id=id).values('CUSTID_alert', 'Panel_id', 'site_name', 'alert_name', 'alert_gen_DandT', 'alert_rec_DandT').last()
    print("flow is here inserted")
    if alert_data:
        models.alerts_notify.objects.create(
            rass_id=id,
            CUSTID_alert=alert_data['CUSTID_alert'],
            Panel_id=alert_data['Panel_id'],
            site_name=alert_data['site_name'],
            alert_name=alert_data['alert_name'],
            alert_gen_DandT=alert_data['alert_gen_DandT'],
            alert_rec_DandT=alert_data['alert_rec_DandT']
        )
        print("data inserted sucessfully in model" )
    return JsonResponse({'success': True})

def closeAlert(request , alert_id):
    try:
        alert = models.alerts_notify.objects.get(id=alert_id)
        alert.status = 'closed'
        alert.save()
        return JsonResponse({'success': True})
    except models.alerts_notify.DoesNotExist:
        return JsonResponse({'error': 'Alert not found'}, status=404)

from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

@receiver(post_save, sender=models.alerts_notify)
def notification_created(sender, instance, created, **kwargs):
    try:
        if created:
            print("data is inserted in post save")
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
            'add_alert',
                {
                    "type": "notify",
                    "id": instance.rass_id
                }
            )
            print("data is inserted in post save channel",async_to_sync(channel_layer.group_send))
    except Exception as e:
        print('error is here ',str(e))
