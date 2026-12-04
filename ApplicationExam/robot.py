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

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)

# this callback runs whenever a message is received
def on_message(client, userdata, msg):
    global button_state, pot_value
    data = json.loads(msg.payload.decode())

    print('Received Data:', data)

    button_state = data["Button_State"]
    pot_value = data["Potentiometer_Value"]


first_name = sys.argv[1]
last_name = sys.argv[2]

# flipped but both are subscribed as necessary for the remote control and robot to communicate with each other
pub_topic_name = last_name + '/robot/position_update'
sub_topic_name = first_name + '/remote_control/remote_control_update'

x_position = 0.0
y_position = 0.0
heading = 0.0
speed = 0.5
button_state = 0
pot_value = 0

LED_PIN = 12
GPIO.setmode(GPIO.BOARD)
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)

adc_utils.initialize_adc()

#set up MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()



try:
    while True:

        
        photo_value = adc_utils.read_adc()
        photo_voltage = (photo_value / 4095.0) * 3.3
        print("Raw ADC:", photo_value)
        print("Voltage:", photo_voltage)

        if photo_voltage > 1.65:
            GPIO.output(LED_PIN, GPIO.HIGH)
            print("LED ON")
        else:
            GPIO.output(LED_PIN, GPIO.LOW)
            print("LED OFF")

        
        if button_state == 1:
            heading = (pot_value / 13.0) * 135.0
            heading = heading % 360.0
            # need to take in data from remote_control.py and then update heading and position
            x_position += speed * 0.1 * math.cos(math.radians(heading))
            y_position += speed * 0.1 * math.sin(math.radians(heading))
            print(f"X Position: {x_position:.2f}, Y Position: {y_position:.2f}, Heading: {heading:.2f}")
            command_center_payload = {'speed_publisher_name': last_name, 'x_position': x_position, 'y_position': y_position, 'heading': heading}
            client.publish(pub_topic_name, payload=json.dumps(command_center_payload), qos=0, retain=False)

        time.sleep(0.1)

except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    client.loop_stop()
    client.disconnect()
    sys.exit()