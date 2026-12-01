import time
import sys
import os
import RPi.GPIO as GPIO
import math
sys.path.insert(0, '/home/pi/Documents/NickCassoRPiFiles2/control_center')
sys.path.insert(0, '/home/pi/Documents/NickCassoRPiFiles2/utilities')
from control_center.mqtt_fan import call_back
import pwm_utils
import spidev
import paho.mqtt.client as mqtt
import json

first_name = "Nick"
last_name = "Casso"

pub_topic_name = first_name + '/remote_control/remote_control_update'
sub_topic_name = last_name + '/robot/position_update'

CALLBACK = True
SENSE_PIN = 16
GPIO.setmode(GPIO.BOARD)
GPIO.setup(SENSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.add_event_detect(SENSE_PIN, GPIO.RISING, callback=call_back)

#set up MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()




