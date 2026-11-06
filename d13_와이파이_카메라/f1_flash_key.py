"""PC 에서 실행: 키를 누를 때마다 ESP32-CAM 플래시(GPIO4) 밝기가 5% 씩 변한다.
최대(MAX_PCT)에 닿으면 감소로 바뀌고, 0% 에 닿으면 다시 증가한다. q 를 누르면 끄고 종료.
실행: python f1_flash_key.py        (Windows 전용: msvcrt 로 키를 바로 읽는다)
"""
import sys, time
import msvcrt
import serial

PORT = "COM3"        # ★ 장치 관리자의 'USB-SERIAL CH340(COMx)' 번호
STEP_PCT = 5         # 키 한 번에 바뀌는 양
MAX_PCT = 100        # 최대 밝기(%). 눈에 직접 비추지 말 것
START_PCT = 20


def next_level(pct, direction):
    """다음 밝기와 방향을 돌려준다. 끝에 닿으면 방향이 뒤집힌다."""
    pct += STEP_PCT * direction
    if pct >= MAX_PCT:
        pct, direction = MAX_PCT, -1
    elif pct <= 0:
        pct, direction = 0, 1
    return pct, direction


def send(s, line):
    s.write(line.encode() + b"\r\n")
    time.sleep(0.15)
    s.read(s.in_waiting)


def main():
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = PORT, 115200, 0.2
    s.dtr = False          # 열 때 보드가 리셋되지 않게
    s.rts = False
    s.open()
    s.write(b"\x03\x03")   # 실행 중인 것을 멈추고 REPL 로
    time.sleep(0.3)
    s.read(s.in_waiting)
    send(s, "from machine import Pin, PWM")
    send(s, "f = PWM(Pin(4), freq=1000)")

    pct, direction = START_PCT, 1
    send(s, "f.duty_u16(%d)" % (65535 * pct // 100))
    print("아무 키나 누르면 %d%% 씩 변합니다. q = 끄고 종료" % STEP_PCT)
    print("현재 %3d%%" % pct)
    try:
        while True:
            key = msvcrt.getwch()
            if key in ("q", "Q"):
                break
            pct, direction = next_level(pct, direction)
            send(s, "f.duty_u16(%d)" % (65535 * pct // 100))
            print("현재 %3d%% %s" % (pct, "▲" if direction > 0 else "▼"))
    finally:
        send(s, "f.duty_u16(0)")
        send(s, "f.deinit()")
        s.close()
        print("끔")


if __name__ == "__main__":
    main()
