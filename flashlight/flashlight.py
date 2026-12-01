import RPi.GPIO as GPIO
# test comment
import sys
# maybe figure out time later
import time
BUTTON_0_PIN = 16
LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN)
GPIO.setup(LED_0_PIN, GPIO.OUT)
prev_input_level = 0
current_input_level = 0
led_state = 0
try:
    while True:
        #read current input level
        current_input_level = GPIO.input(BUTTON_0_PIN)
        #check current and previous level to see if there is a rising edge
        if current_input_level == GPIO.HIGH and prev_input_level == GPIO.LOW:
        #toggle led state
            led_state = not led_state
            GPIO.output(LED_0_PIN, led_state)
            time.sleep(0.05)

        prev_input_level = current_input_level
    time.sleep(0.01)
except KeyboardInterrupt:
    print("A Keyboard interrupt was received, the program will not exit")
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit()