from machine import Pin, PWM
import time

melody_buzzer = PWM(Pin(6, Pin.OUT), freq=100, duty=0)
melody_buzzer.duty(0)  

DO = 261
RE = 293
MI = 329
FA = 349
SOL = 392
RA = 440
SI = 493
DO = 523

DUTY_NUM = 1023

frequency_list = [DO, RE, MI, FA, SOL, RA, SI, DO]

try:
    while True:
        for frequency in frequency_list:
            melody_buzzer.duty(DUTY_NUM) 
            melody_buzzer.freq(int(frequency))
            time.sleep_ms(200)  
except:
    melody_buzzer.duty(0) 