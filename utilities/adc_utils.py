import spidev
spi = 0

def initialize_adc():
    global spi
    device = 0
    bus = 0
    #Enable SPI
    spi = spidev.SpiDev()
    spi.open(bus, device)
    spi.max_speed_hz = 100000

def read_adc():
    global spi
    # three lists corrresponds to 3 different arrays of addresses
    mosi_data = [0x06, 0x00, 0x00]
    miso_data = spi.xfer(mosi_data.copy())
    # read into later
    final_value = ((miso_data[1] & 0x0F) << 8) + miso_data[2]
    return final_value

def cleanup():
    global spi
    spi.close()

def read_adc_1():
    global spi
    # three lists corrresponds to 3 different arrays of addresses
    mosi_data = [0x06, 0x40, 0x00]
    miso_data = spi.xfer(mosi_data.copy())
    # read into later
    final_value = ((miso_data[1] & 0x0F) << 8) + miso_data[2]
    return final_value
