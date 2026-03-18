from django.contrib import admin
from django.urls import path 
from intrusion import views 

urlpatterns = [
    
    
    path('CMS-SV/', views.cmssv, name="login"),



    path('SAMDash/', views.SAMDash, name="SAMDash"),
    path('create-User/', views.createUser, name="createUser"),
    path('Send-Cmd/', views.SendCmd, name="SendCmd"),
    path('View-Sites/', views.ViewSites, name="ViewSites"),



    path('AMDash/', views.AMDash, name="AMDash"),
    path('alerts/', views.alerts, name="alerts"),
    path('open-alert/<Customer_id>', views.openview, name="openview"),
    path('open-alert-page/<Customer_id>', views.openviewpage, name="openviewpage"),
    path('openalertjsonre/', views.openalertjsonre, name="openalertjsonre"),
    path('close-alert/<CUSTID_alert>', views.closeview, name="closeview"),
    path('sites/', views.sites, name="sites"),
    path('create-noc/',views.createnoc, name="createnoc"),
    path('create-customer/',views.createcustomer, name="createcustomer"),
    path('command/', views.command, name="command"),
    path('ping-check/<int:id>', views.ping_check, name="ping_check"),
    path('cmdsite/<Customer_id>', views.cmdsite, name="cmdsite"),
    path('sncmd/<Panel_ID>', views.sncmd, name="sncmd"),
    path('cam-view/<int:id>', views.camview, name="camview"),
    path('reports/', views.reports, name="reports"),
    path('month_report_excel/', views.month_report_excel, name="month_report_excel"),
    path('custom_report_excel/', views.custom_report_excel, name="custom_report_excel"),
    path('all_custom_report_excel/', views.all_custom_report_excel, name="all_custom_report_excel"),
    path('close-open-alert/<int:id>', views.closeopenalert, name="closeopenalert"),
    path('close-open-alert-update/<int:id>', views.closeopenalertupdate, name="closeopenalertupdate"),


   

    path('NOCDash/', views.NOCDash, name="NOCDash"),
    path('Alerts/', views.Alerts, name="Alerts"),
    path('Sites/', views.Sites, name="Sites"),
    path('Command/', views.Command, name="Command"),
    path('Reports/', views.Reports, name="Reports"),



    path('SUDash/', views.SUDash, name="SUDash"),
    path('view-alerts/', views.viewalerts, name="viewalerts"),
    path('view-alerts-page/', views.viewalertspage, name="viewalertspage"),
    path('viewalertjsonre/', views.viewalertjsonre, name="viewalertjsonre"),
    path('Close-Alert/<int:id>', views.closealert, name="closealert"),
    path('Close-Alert-Update/<int:id>', views.closealertupdate, name="closealertupdate"),
    path('close-alert-view/<CUSTID_alert>', views.closealertview, name="closealertview"),
    path('cam-viewSU/<int:id>', views.camviewSU, name="camviewSU"),
    path('view-sites/', views.viewsites, name="siteinfo"),
    path('site-info/<int:id>', views.siteinfo, name="viewsites"),
    path('send-command/', views.sendcommand, name="sendcommand"),
    path('Ping-Check/<int:id>', views.pingcheck, name="pingcheck"),
    path('sncmdSU/<Panel_ID>', views.sncmdSU, name="sncmdSU"),
    path('generate-reports/', views.generatereports, name="generatereports"),
    path('month_report_excel_SU/', views.month_report_excel_SU, name="month_report_excel_SU"),
    path('custom_report_excel_SU/', views.custom_report_excel_SU, name="custom_report_excel_SU"),
    path('all_custom_report_excel_SU/', views.all_custom_report_excel_SU, name="all_custom_report_excel_SU"),



    path('UDash/', views.UDash, name="UDash"),
    path('zone_status/', views.zonestatus, name="zonestatus"),
    path('view-alert/', views.viewalert, name="viewalert"),
    path('view-alert-page/', views.viewalertpage, name="viewalertpage"),
    path('viewalertjsonreU/', views.viewalertjsonreU, name="viewalertjsonreU"),
    path('Close-AlertU/<int:id>', views.closealertU, name="closealertU"),
    path('Close-Alert-UpdateU/<int:id>', views.closealertupdateU, name="closealertupdateU"),
    path('close-alert-viewU/<CUSTID_alert>', views.closealertviewU, name="closealertviewU"),
    path('view-site/', views.viewsite, name="viewsite"),
    path('site-infoU/<int:id>', views.siteinfoU, name="viewsitesU"),
    path('send-cmd/', views.sendcmd, name="sendcmd"),
    path('Ping-CheckU/<int:id>', views.pingcheckU, name="pingcheckU"),
    path('sncmdU/<Panel_ID>', views.sncmdU, name="sncmdU"),
    path('cam-viewU/<int:id>', views.camviewU, name="camviewU"),


    path('logout/', views.logout, name="logout"),



    #adding admin                                                  
    path('add-adm/', views.addadm, name="add-adm"),                             #adding admin data to the database with +add admin modal.
    path('edt-adm/<int:id>', views.edtadm, name="edt-adm"),                     #editing admin data to the database with edtadm page.
    path('updt-adm/<int:id>', views.updtadm, name="updt-adm"),                  #updating admin data into the database from edtadm page.
    path('dlt-adm/<int:id>', views.dltadm, name="dlt-adm"),                     #deleting admin from the database.


   
   #adding noc
   path('add-noc/', views.addnoc, name="add-noc"),                              #adding noc data into the database
   path('edt-noc/<int:id>', views.edtnoc, name="edt-noc"),                      #editing noc data from the frontend
   path('updt-noc/<int:id>', views.updtnoc, name="updt-noc"),                   #updating noc data in the database
   path('del-noc/<int:id>', views.delnoc, name="del-noc"),                      #deleting noc data from the database



   #adding customer 
   path('add-customer/', views.addcustomer, name="add-customer"),                #adding customer into the database
   path('edt-customer/<int:id>', views.edtcustomer, name="edt-customer"),       #edting customer from the frontend
   path('updt-customer/<int:id>', views.updtcustomer, name="updt-customer"),    #updating customer info in the database
   path('del-customer/<int:id>', views.delcustomer, name="del-customer"),       #deleting customer from the database



   #adding super user and user  
   path('add-user/', views.adduser, name="add-user"),                #adding customer into the database
   path('edt-user/<int:id>', views.edtuser, name="edt-user"),        #edting customer from the frontend
   path('updt-user/<int:id>', views.updtuser, name="updt-user"),     #updating customer info in the database
   path('del-user/<int:id>', views.deluser, name="del-user"),        #deleting customer from the database



   #Starting server of 8 zone panel
   #path('start-server/', views.zone_8_6500_server, name="start-server-8"),

   #Starting server for 34 zone panel
   path('Start-Server/', views.zone_34_6550_server, name="start-server-34"),



   #adding site
   path('add-site/', views.addsite, name="add-site"),                             #adding site to the database 
   path('edt-site/<int:id>', views.edsite, name="edt-site"),                     #editing admin data to the database with edtadm page.
   path('read-site/<int:id>', views.readsite, name="read-site"),
   path('updt-site/<int:id>', views.updtsite, name="updt-site"),                  #updating admin data into the database from edtadm page.
   path('dlt-site/<int:id>', views.dltsite, name="dlt-site"),                     #deleting admin from the database. 
   

   #testin site
   path('test/', views.test, name="test"),
   path('add-test-site/', views.addtestsite, name="add-test-site"),
   path('del-t-site/<int:id>', views.deltsite, name="deltsite"),
   path('live-test/<panel_id>', views.livetest, name="live-test"),
   path('edt-item/<int:id>', views.edtitem, name="edt-item"),
   path('add-item/', views.additem, name="add-item"),
   path('del-item/<int:id>', views.delitem, name="delitem"),
   path('update-item/<int:id>', views.updateitem, name="updateitem"),

   #add url for websocket rass_alert
    path('Header/', views.Header, name="HEADER"),
    path('alert-notify/', views.alertNotify, name='alertNotify'),
    path('close-alert/', views.closeAlert, name='close_alert'),
    path('update-alert/<alert_id>/', views.closeAlert, name='update_alert'),
    path('all-alerts/', views.alertsdata, name="all-alerts"),
    path('all-alerts-page/', views.alertsdatapage, name="all-alerts-page"),

    # call url through server8zone script
    path('notify-data/<id>', views.addNotifyAlert, name="notify-data"),
]
