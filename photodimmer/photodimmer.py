import time
import sys
import os
import spidev
import RPi.GPIO as GPIO
sys.path.insert(0, '/home/pi/Documents/NickCassoRPIFiles/utilities')
PWM_PATH = "/sys/class/pwm/pwmchip0"
import pwm_utils
import adc_utils
pwm = pwm_utils.HW_PWM(2000)
BUTTON_0_PIN = 16
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN)
adc_utils.initialize_adc()
try:
    print("Cover the photosensor and press the push button")
    found_edge = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
    while found_edge == None:
        found_edge = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
    covered_value = (adc_utils.read_adc() / 4095.0) * 3.3
    print("Shine a flashlight on the photosensor and press the push button")
    found_edge = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
    while found_edge == None:
        found_edge = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
    lit_value = (adc_utils.read_adc() / 4095.0) * 3.3
    while True:
        curr_voltage = (adc_utils.read_adc() / 4095.0) * 3.3
        duty_cycle_percent = ((curr_voltage - lit_value) / (covered_value - lit_value)) * 100.0
        pwm.set_duty_cycle(duty_cycle_percent)
        time.sleep(0.1)
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    pwm.set_duty_cycle(0.0)
    adc_utils.cleanup()
    GPIO.cleanup()
    sys.exit()