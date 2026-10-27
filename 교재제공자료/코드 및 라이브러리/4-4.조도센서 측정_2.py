from machine import Pin, PWM
from machine import ADC
import time

cds_sensor=ADC(Pin(8))
cds_sensor.atten(ADC.ATTN_11DB)

LED_RED = PWM(Pin(21), freq=1000, duty=0)
LED_GREEN = PWM(Pin(47), freq=1000, duty=0)
LED_BLUE = PWM(Pin(48), freq=1000, duty=0)

max_duty = 1023

while True:
    cds_value = cds_sensor.read()
    duty = cds_value
    print(cds_value)
    
    if cds_value < 500:
        LED_RED.duty(duty)
        LED_GREEN.duty(duty)
        LED_BLUE.duty(duty)
    else:
        LED_RED.duty(max_duty - duty)
        LED_GREEN.duty(max_duty - duty)
        LED_BLUE.duty(max_duty - duty)
        
    time.sleep(0.5)
