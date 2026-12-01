import time
import spidev
import sys
sys.path.insert(0, '/home/pi/Documents/NickCassoRPiFiles2/utilities')
import adc_utils
vref = 3.3
adc_utils.initialize_adc()
# Report the channel voltage to the terminal
try:
    while True:
    # Changed value
        adc_value = adc_utils.read_adc_1()
        print('adc = ', adc_value)
        voltage = (adc_value / 4095.0) * vref
        print('voltage = ', voltage)
        time.sleep(0.2)
except KeyboardInterrupt:
    print('Closing SPI')
    adc_utils.cleanup()