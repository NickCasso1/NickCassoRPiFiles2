import time
import sys
import os
import RPi.GPIO as GPIO
import math
sys.path.insert(0, '/home/pi/NickCassoRPiFiles2/utilities')
sys.path.insert(0, '/home/pi/NickCassoRPiFiles2/control_center')
# sys.path.insert(0, '/home/pi/NickCassoRPiFiles2/utilities/pwm_utils.py')
# from utilities import adc_utils
# import command_center
import adc_utils

import spidev
import paho.mqtt.client as mqtt
import json
SENSE_PIN = 22
def rising_edge_callback(BUTTON_0_PIN):
    GPIO.output(SENSE_PIN, GPIO.HIGH)
    print("In rising_edge_callback")
    while GPIO.input(BUTTON_0_PIN) == GPIO.HIGH:
        print("abc")
        time.sleep(0.1)
    GPIO.output(SENSE_PIN, GPIO.LOW)
    print("Leaving callback")

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)

# this callback runs whenever a message is received
def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    rpm_publisher_name = data["rpm_publisher_name"]
    fan_rpm_value = data["fan_rpm_value"]
    f = open("rpm_value_file", "a")
    rpm_string = rpm_publisher_name + "'s fan is running at " + str(fan_rpm_value) + " rpm" + "\n"
    f.write(rpm_string)
    f.close()

first_name = "Nick"
last_name = "Casso"

# flipped but both are subscribed as necessary for the remote control and robot to communicate with each other
pub_topic_name = last_name + '/robot/position_update'
sub_topic_name = first_name + '/remote_control/remote_control_update'

#set up MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

x_position = 0.0
y_position = 0.0
heading = 0.0
speed = 0.5
button_state = 0
SENSE_PIN = 16
GPIO.setmode(GPIO.BOARD)
GPIO.setup(SENSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.add_event_detect(SENSE_PIN, GPIO.RISING, callback=rising_edge_callback, bouncetime=10)

try:
    while button_state == GPIO.input(SENSE_PIN):
        # need to take in data from remote_control.py and then update heading and position
        x_position += speed * math.cos(math.radians(heading))
        y_position += speed * math.sin(math.radians(heading))
        # heading is calculated as the angle between the x and y positions, converted to degrees
        heading = math.hypot(x_position, y_position) * 180 / math.pi
        time.sleep(10)
        command_center_payload = {'speed_publisher_name': last_name, 'x_position': x_position, 'y_position': y_position, 'heading': heading}
        client.publish(pub_topic_name, payload=json.dumps(command_center_payload), qos=0, retain=False)

except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.cleanup()
    client.loop_stop()
    client.disconnect()
    sys.exit()