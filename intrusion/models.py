from django.db import models
from django.db.models.aggregates import Max
from django.db.models.fields import IntegerField
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
# Create your models here.

#custom user manager
#class MyUserManager (BaseUserManager):
#    def create_user(self, Role, admin_id, f_name, l_name, user_name, user_pwd, max_site=None, customer_id=None):
#        if not Role:
#            raise ValueError("Please specify a role")
#        if not admin_id:
#            raise ValueError("Please provide a admin ID")
##        if not f_name:
#            raise ValueError("Please give the first name")
#        if not l_name:
#            raise ValueError("Please give a last_name")
#        if not user_name:
##            raise ValueError("Please specify a username")
 #       if not user_pwd:
 #           raise ValueError("Please specify a password")
        
  #      user = self.model(
#            Role=Role,
#            admin_id=admin_id,
#            f_name=f_name,
#            l_name=l_name,
#            user_name=user_name,
#            user_pwd =user_pwd,
#            max_site=max_site,
#            customer_id=customer_id
#        )
#        user.set_unusable_password()
#        user.set_unusable_last_login()
#        user.save(using=self._db)
#        return user

#to store user information, Super admin, admin, noc
class user_info (models.Model):                                         #user table
    Role = models.CharField(max_length=50)                              #user role
    admin_id = models.CharField(max_length=6)                           #admin ID
    customer_id = models.CharField(max_length=4, null=True)             #customer id to connect user with a customer, used for super user and user
    f_name = models.CharField(max_length=50)                            #first name  
    l_name = models.CharField(max_length=50)                            #last name
    user_name = models.CharField(max_length=50)                         #username
    user_pwd = models.CharField(max_length=50)                          #password
    max_site = models.CharField(max_length=100,null=True)               #maximum site assigned to the admin 
    status = models.CharField(max_length=15, default="active")


#To store customer information and there corresponsing super user and user
class customer_info (models.Model):
    Admin_id = models.CharField(max_length=6)                           #admin ID
    Admin_name = models.CharField(max_length=50)                        #admin first name
    Customer_id = models.CharField(max_length=7)                        #customer ID
    Customer_name = models.CharField(max_length=50)                     #customer name
    



#To Store alert name based on SIA of 8-zone panel. 
class RASS_zone_8 (models.Model):
    Alert_name = models.CharField(max_length=50)                        #alert name of the alert code receieved from the panel
    Alert_code = models.CharField(max_length=6)                        #alert code reveived form the panel
    Zone_no = models.CharField(max_length=10)                           #Zone no. of the panel from where alert code has came
    S_code = models.CharField(max_length=10)                            #main code to differentiate between alert type



#To store site informtaion. 
class sites (models.Model):
    ADMID = models.CharField(max_length=6)
    ADM_NAME = models.CharField(max_length=50)
    CUSTID = models.CharField(max_length=7)
    CUST_NAME = models.CharField(max_length=50)
    Phase = models.CharField(max_length=50)
    Site_Type = models.CharField(max_length=50)
    Bank_NBFC_Name = models.CharField(max_length=50, null=True)
    Site_Name = models.CharField(max_length=50)
    ATMID_1 = models.CharField(max_length=50, null=True)
    ATMID_2 = models.CharField(max_length=50, null=True)
    ATMID_3 = models.CharField(max_length=50, null=True)
    ATMID_4 = models.CharField(max_length=50, null=True)
    Site_State = models.CharField(max_length=100)
    Site_City = models.CharField(max_length=100)
    Site_Address = models.CharField(max_length=300)
    Site_installation_date = models.CharField(max_length=50)
    Site_image_date = models.CharField(max_length=50)
    Site_live_date = models.CharField(max_length=50)
    Router_Model = models.CharField(max_length=50)
    Router_IP = models.CharField(max_length=50)
    Router_SIM_Company = models.CharField(max_length=50)
    Router_SIM_No = models.CharField(max_length=50)
    Router_Mobile_No = models.CharField(max_length=50)
    Panel_Model = models.CharField(max_length=100)
    Panel_ID = models.CharField(max_length=6)
    Panel_IP = models.CharField(max_length=50)
    Panel_S_No = models.CharField(max_length=50)
    Panel_Board_No = models.CharField(max_length=50)
    Panel_Rabbo_No = models.CharField(max_length=50)
    Panel_Dialer_No = models.CharField(max_length=50)
    Dialer_SIM_Company = models.CharField(max_length=50)
    Dialer_SIM_No = models.CharField(max_length=50)
    Dialer_Mobile_No = models.CharField(max_length=50)
    DVR_Brand = models.CharField(max_length=50)
    DVR_Model = models.CharField(max_length=50)
    DVR_IP = models.CharField(max_length=50)
    DVR_username = models.CharField(max_length=50)
    DVR_password = models.CharField(max_length=50)
    Surveillance_no = models.CharField(max_length=50, null=True)
    BM_no = models.CharField(max_length=50, null=True)
    Local_Police_Station_no = models.CharField(max_length=50, null=True)
    Guard_no = models.CharField(max_length=50, null=True)
    Alert_no = models.CharField(max_length=50, null=True)
    Sms_alerts = models.BooleanField(default=False)
    No_of_zones = models.CharField(max_length=50, null=True)
    




class rass_alerts (models.Model):
    ADMID_alert = models.CharField(max_length=6)                  #will be extracted from sites table 
    CUSTID_alert = models.CharField(max_length=7)                 #will be extracted from sites table
    Panel_id = models.CharField(max_length=50)                    #will be extracted from tcp alert
    site_name = models.CharField(max_length=50)                   #will be extracted from sites table
    alert_name = models.CharField(max_length=50)                  #will be extracted from zone table
    alert_gen_DandT = models.CharField(max_length=50)             #will be extracted from tcp alert
    alert_rec_DandT = models.CharField(max_length=50)             #will be created with datetime module
    status = models.CharField(max_length=6, default="open")       #bydefault the status of all the alerts will be open
    close_reason = models.CharField(max_length=100, null=True)    #reason of being closed. 
    close_date = models.CharField(max_length=10, null=True)       #date on which the alert has been closed
    closing_person = models.CharField(max_length=20, null=True)   #role of the person who has closed the alert
    closing_timing = models.CharField(max_length=20, null=True)
    dvr_ip = models.CharField(max_length=50, null=True)           #for cam visibility
    Two_way_person_name = models.CharField(max_length=30, null=True)
    Two_way_doneORnot = models.CharField(max_length=5,null=True)
    Email_sentORnot = models.CharField(max_length=5, null=True)
    comment = models.CharField(max_length=50, null=True)
    Gen_date = models.DateField()                                 #alert generation date
    Gen_month = models.CharField(max_length=20)                   #alert generation month
    Gen_year = models.CharField(max_length=10)                    #Year of generation


    
    
class null_table (models.Model):
    null_column = models.CharField(max_length=10)                  #will be extracted from sites table



class testing_sites (models.Model):
    ADMID = models.CharField(max_length=6)
    ADM_NAME = models.CharField(max_length=50)
    CUSTID = models.CharField(max_length=7)
    CUST_NAME = models.CharField(max_length=50)
    site_name = models.CharField(max_length=100, null=True)
    panel_id = models.CharField(max_length=6)
    phase = models.CharField(max_length=50)


class testing_item (models.Model):
    ADMID = models.CharField(max_length=6)
    ADM_NAME = models.CharField(max_length=50)
    CUSTID = models.CharField(max_length=7)
    CUST_NAME = models.CharField(max_length=50)
    panel_id = models.CharField(max_length=6)
    item_name = models.CharField(max_length=100)
    item_location = models.CharField(max_length=100)
    item_quantity = models.CharField(max_length=3)
    testing_status = models.CharField(max_length=25)
    testing_image = models.ImageField(upload_to='static/uploads/', null=True, blank=True)


class alerts_notify (models.Model): 
    rass_id = models.CharField(max_length=50,null=True)               
    CUSTID_alert = models.CharField(max_length=7,null=True) 
    Panel_id = models.CharField(max_length=50,null=True)    
    site_name = models.CharField(max_length=50 ,null=True)             
    alert_name = models.CharField(max_length=50 , null=True)  
    alert_gen_DandT = models.CharField(max_length=50, null=True)             
    alert_rec_DandT = models.CharField(max_length=50, null=True)           
    status = models.CharField(max_length=6, default="open")

class zone_status(models.Model):
    Panel_id = models.CharField(max_length=50)
    Zone_no = models.IntegerField()

    STATUS = [
        ("disabled","Disabled"),
        ("alarmed","Alarmed"),
        ("restored","Restored"),
        ("disarmed","Disarmed"),
    ]

    status = models.CharField(max_length=20,choices=STATUS,default="normal")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("Panel_id","Zone_no")
