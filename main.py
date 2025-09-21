from machine import Pin
import utime

ACTIVE_LOW   = False   
DELAY        = 0.12
DEBOUNCE_MS  = 25

# 10 LEDs: bit0..bit9 -> GPIO (LSB..MSB)
BIT_PINS = [3,4,5,9,19,20,21,22,18,17]
D = [Pin(g, Pin.OUT) for g in BIT_PINS]

def _write10(x):
    v = (x & 0x3FF) if not ACTIVE_LOW else ((~x) & 0x3FF)
    for i,p in enumerate(D): p.value((v>>i)&1)

def Off(): _write10(0x000)

def On_Off_LEDs(dt):
    _write10(0x3FF); utime.sleep(dt)
    Off();           utime.sleep(dt)

def Nibbles(dt):
    _write10(0x01F); utime.sleep(dt)   # bits 0..4
    _write10(0x3E0); utime.sleep(dt)   # bits 5..9

def Half_Nibbles_Right(dt):
    for v in (0x003,0x00C,0x030,0x0C0,0x300):
        _write10(v); utime.sleep(dt)

def Half_Nibbles_Left(dt):
    for v in (0x300,0x0C0,0x030,0x00C,0x003):
        _write10(v); utime.sleep(dt)

def Shift_Right(dt):
    for v in (0x001,0x002,0x004,0x008,0x010,0x020,0x040,0x080,0x100,0x200):
        _write10(v); utime.sleep(dt)

def Shift_Left(dt):
    for v in (0x200,0x100,0x080,0x040,0x020,0x010,0x008,0x004,0x002,0x001):
        _write10(v); utime.sleep(dt)

def ZigZag(dt=DELAY): Shift_Right(dt); Shift_Left(dt)

# === Botones en GP8, GP11, GP13 ===
IN_PINS = [8, 11, 13]
B = [Pin(p, Pin.IN, Pin.PULL_UP) for p in IN_PINS]

def read_combo():
    # Con PULL_UP: b.value()==1 suelto, 0 presionado
    b1,b2,b3 = (B[0].value(), B[1].value(), B[2].value())
    utime.sleep_ms(DEBOUNCE_MS)
    if (b1,b2,b3) == (B[0].value(), B[1].value(), B[2].value()):
        # tabla
        return (1-b1, 1-b2, 1-b3)
    return read_combo()

ACTIONS = {
    (0,0,0): Off,
    (0,0,1): lambda: On_Off_LEDs(DELAY),
    (0,1,0): lambda: Nibbles(DELAY),
    (0,1,1): lambda: Half_Nibbles_Right(DELAY),
    (1,0,0): lambda: Half_Nibbles_Left(DELAY),
    (1,0,1): lambda: Shift_Right(DELAY),
    (1,1,0): lambda: Shift_Left(DELAY),
    (1,1,1): lambda: ZigZag(DELAY),
}

print("Botones en GP8/GP11/GP13. Tabla: 0=suelto, 1=presionado.")
while True:
    ACTIONS.get(read_combo(), Off)()
    utime.sleep(0.02)
