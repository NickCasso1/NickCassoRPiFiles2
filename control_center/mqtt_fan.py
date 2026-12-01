import time
import sys
import os
import RPi.GPIO as GPIO
import math
sys.path.insert(0, '/home/pi/Documents/NickCassoRPIFiles2/utilities')
import pwm_utils
import spidev
import paho.mqtt.client as mqtt
import json

SENSE_PIN = 22

CALLBACK = True
average = 0.0
count = 0.0
list = []
time_stamp_initial = time.perf_counter()

my_name = "nick"
other_name = "joe"

pub_topic_name = my_name + '/mqtt_fan/fan_rpm_value'
sub_topic_name = other_name + '/command_center/desired_speed'
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker ")
    print("Conncted with result code:", rc)
    print("Subscribing to topic:", sub_topic_name)
    client.subscribe(sub_topic_name)

def on_message(client, userdata, msg):
    print("MESSAGE RECEIVED:", msg.payload.decode())
    data = json.loads(msg.payload.decode())

    desired_speed = float(data["desired_speed"])
    speed_identifier = data["speed_publisher_name"]
    print(f"Received desired speed: {desired_speed} from {speed_identifier}")
    pwm_value = math.fabs(desired_speed-100.0)
    pwm.set_duty_cycle(pwm_value)

# GPIO.add_event_detect

def call_back(channel):
    list.append(time.perf_counter()-time_stamp_initial)
    if len(list) == 11:
        #print("Time:", list[10] - list[0])
        #print("RPM:", average)
        frequency = 10 / (list[10] - list[0])
        rpm = frequency * 30
        payload = "rpm_publisher_name: " + my_name + ", fan_rpm_value: " + str(rpm)
        print(rpm)
        list.clear()

GPIO.setmode(GPIO.BOARD)
GPIO.setup(SENSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.add_event_detect(SENSE_PIN, GPIO.RISING, callback=call_back)
pwm = pwm_utils.HW_PWM(25000)
pwm.set_duty_cycle(100.0)
#set up MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

try:
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    GPIO.cleanup()
    pwm.set_duty_cycle(100.0)
    client.loop_stop()
    client.disconnect()
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    sys.exit()