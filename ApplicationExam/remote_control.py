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
    data = json.loads(msg.payload.decode())

    x_position = data["x_position"]
    y_position = data["y_position"]
    heading = data["heading"]

    print(f"{x_position:.2f}, {y_position:.2f}, {heading:.2f}")


first_name = sys.argv[1]
last_name = sys.argv[2]

pub_topic_name = first_name + '/remote_control/remote_control_update'
sub_topic_name = last_name + '/robot/position_update'

SENSE_PIN = 16

button_state = 0
pot_value = 0

previous_button_state = 0
previous_pot_value = 0

adc_utils.initialize_adc()
GPIO.setmode(GPIO.BOARD)
GPIO.setup(SENSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
#set up MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()


try:
    while True:
        #input button state and potentiometer value are read in the callback function and published to the MQTT broker
        button_state = GPIO.input(SENSE_PIN)
        pot_value = adc_utils.read_adc_1() # my value is read in channel 1 in this function.
        # find logic to transfer 0-4095 to -13 to 13 for this value
        pot_value = round(13 - (pot_value / 4095) * 26)

        if(button_state != previous_button_state or (button_state == 1 and pot_value != previous_pot_value)):
            command_center_payload = {'speed_publisher_name': first_name, 'Button_State': button_state, 'Potentiometer_Value': pot_value}
            client.publish(pub_topic_name, payload=json.dumps(command_center_payload), qos=0, retain=False)
            print("Publishing:", command_center_payload)
            print("Topic:", pub_topic_name)
            print("Button State:", button_state)
            print("Potentiometer Value:", pot_value)

        previous_button_state = button_state
        previous_pot_value = pot_value
        time.sleep(0.1)
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.cleanup()
    client.loop_stop()
    client.disconnect()
    sys.exit()




