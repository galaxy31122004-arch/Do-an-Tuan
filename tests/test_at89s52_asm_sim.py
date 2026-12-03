"""Run the AT89S52 assembly firmware (v0.5.0+) in uCsim; no programmer or real hardware.

Stubs (simulator ROM patches, test only): I2C_START/I2C_WRITE answer ACK so the OLED
code paths run; DHT_READ returns a fixed reading in the full-loop test. Control frames
are injected into the RX buffer at CONTROL, not through a physical UART receiver.
The DHT test drives P3.2 with timed 26/70 us pulses against the real DHT_CAP.
"""
import argparse
import datetime as dt
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--s51', default='s51')
parser.add_argument('--fw', type=Path, default=ROOT / 'firmware/v0.5.0/at89s52')
args = parser.parse_args()
build = args.fw / 'build'
listing = (build / 'main_sdas.lst').read_text(errors='replace')
source = (args.fw / 'main.asm').read_text(encoding='utf-8')


def label(name):
    m = re.search(r'^\s+([0-9A-F]{6})\s.*?\s\d+\s' + re.escape(name) + r':', listing, re.M)
    return int(m[1], 16)


def data(name):
    m = re.search(r'^' + re.escape(name) + r'\s+(?:DATA|EQU|BIT)\s+([0-9A-F]+)h?\b', source, re.M | re.I)
    return int(m[1], 16)


def put(memory, offset, values):
    return f'set memory {memory} {offset:#x} ' + ' '.join(f'{x:#x}' for x in values)


def run(commands):
    result = subprocess.run([args.s51, '-q', '-t', 'C52', '-X', '11059200',
                             os.path.relpath(build / 'main.ihx', ROOT)], cwd=ROOT,
                            input='\n'.join(commands + ['state', 'quit']) + '\n',
                            text=True, capture_output=True, timeout=120)
    output = result.stdout + result.stderr
    assert result.returncode == 0 and 'Stack overflow' not in output, output[-3000:]
    peak = max(int(x, 16) for x in re.findall(r'Most value of stack pointer= 0x([0-9a-f]+)', output))
    assert peak <= 0xFF, output[-3000:]
    return output, peak


def crc(text):
    value = 0
    for char in text.encode():
        value ^= char
        for _ in range(8):
            value = ((value << 1) ^ (7 if value & 128 else 0)) & 255
    return value


def frame(body):
    return f'${body}*{crc(body):02X}'


def inject(text):
    return [put('iram', data('RXBUF'), text.encode() + b'\0'), f'set bit {data("RX_READY"):#x} 1']


def dump(name, size):
    return f'dump iram {data(name):#x} {data(name) + size - 1:#x}'


def read(output, name, size):
    """Last dump of a RAM block as bytes."""
    start = data(name); got = {}
    for line in output.splitlines():
        m = re.match(r'^0x([0-9a-f]{2})\s+((?:[0-9a-f]{2} ){1,8})', line)
        if m:
            base = int(m[1], 16)
            for k, b in enumerate(m[2].split()):
                got[base + k] = int(b, 16)
    return bytes(got[a] for a in range(start, start + size))


ACK = [0xD3, 0x22]  # SETB C; RET
EPOCH = 1793500000
# DHT_READ stub: 65.0 %RH, 33.5 C -> TEMP16 = 335, HUM16 = 650, C = 1
DHT_STUB = [0x75, data('DHTB'), 65, 0x75, data('DHTB') + 1, 0, 0x75, data('DHTB') + 2, 33,
            0x75, data('DHTB') + 3, 5, 0x75, data('TEMP16'), 0x4F, 0x75, data('TEMP16') + 1, 1,
            0x75, data('HUM16'), 0x8A, 0x75, data('HUM16') + 1, 2] + ACK

# 1) Full main loop: T frame, DHT reading, relay decision, M frame on UART, OLED clock line.
cmds = [put('rom', label('I2C_START'), ACK), put('rom', label('I2C_WRITE'), ACK),
        put('rom', label('DHT_READ'), DHT_STUB),
        f'tbreak {label("CONTROL"):#x}', 'run 0'] + inject(frame(f'T,{EPOCH}'))
cmds += [f'break {label("UART_RAW"):#x}']
for _ in range(40):
    cmds += ['run', 'dump sfr 0xe0 0xe0']
cmds += [f'delete', f'break {label("LP_WAIT"):#x}', 'run', dump('LINE', 22), 'dump sfr 0x90 0x90',
         dump('CLK_EPOCH', 4)]
out, peak = run(cmds)
sent = bytes(int(x, 16) for x in re.findall(r'^0xe0 ACC:\s+0b[01]+ 0x([0-9a-f]{2})', out, re.M))
text = sent.split(b'\n')[0].decode()
assert read(out, 'CLK_EPOCH', 4) == EPOCH.to_bytes(4, 'little'), 'T frame not applied'
assert text == frame(f'M,1,{EPOCH},335,650,7'), text
assert re.search(r'0x90 P1:\s+0b11111110', out), 'relay P1.0 must be low (on) at 33.5 C'
local = dt.datetime.fromtimestamp(EPOCH, dt.timezone(dt.timedelta(hours=7))).strftime('%Y-%m-%d %H:%M:%S')
line = read(out, 'LINE', 22).split(b'\0')[0].decode()
assert line == local, (line, local)
print(f'PASS: main loop -> {text}; relay on; OLED clock "{line}"; stack peak {peak:#x}')

# 2) S frame and page 1 screen.
cmds = [put('rom', label('I2C_START'), ACK), put('rom', label('I2C_WRITE'), ACK),
        f'tbreak {label("CONTROL"):#x}', 'run 0'] + inject(frame(f'S,1,0,{EPOCH}'))
cmds += [f'tbreak {label("LP_BTN"):#x}', 'run', dump('LAST_SEND', 4), 'dump iram 0x21 0x21',
         f'set bit {data("PAGE1"):#x} 1', f'set bit {data("FULL_REDRAW"):#x} 1',
         f'tbreak {label("LP_WAIT"):#x}', 'run', dump('LINE', 22)]
out, peak = run(cmds)
assert read(out, 'LAST_SEND', 4) == EPOCH.to_bytes(4, 'little')
flags21 = int(re.findall(r'^0x21\s+([0-9a-f]{2})', out, re.M)[0], 16)
assert flags21 & 0x04 and not flags21 & 0x08, f'WIFI_OK=1, CLOUD_OK=0 expected, 21h={flags21:#x}'
hms = dt.datetime.fromtimestamp(EPOCH, dt.timezone(dt.timedelta(hours=7))).strftime('%H:%M:%S')
assert read(out, 'LINE', 22).split(b'\0')[0].decode() == f'LAST SEND: {hms}'
print(f'PASS: S frame (wifi/cloud/last send), page 1 "LAST SEND: {hms}"')

# 3) DHT11 capture with real pulse timing.
for short, long in [(26, 70), (22, 65), (30, 75)]:
    raw = bytes([65, 0, 25, 0, 90])
    cmds = [f'tbreak {label("CONTROL"):#x}', 'run 0', f'pc {label("DHT_CAP"):#x}',
            'set memory sfr 0xa8 0x80', 'step 20 us', 'set hw port[3] 0xfb', 'step 80 us',
            'set hw port[3] 0xff', 'step 80 us', 'set hw port[3] 0xfb']
    for byte in raw:
        for bit in range(7, -1, -1):
            cmds += ['step 50 us', 'set hw port[3] 0xff',
                     f'step {long if byte & (1 << bit) else short} us', 'set hw port[3] 0xfb']
    cmds += ['step 80 us', dump('DHTB', 5)]
    out, _ = run(cmds)
    assert read(out, 'DHTB', 5) == raw, read(out, 'DHTB', 5)
    print(f'PASS: DHT11 {short}/{long} us pulses, 40 bits decoded')


# 4) R frame: web relay mode; bad CRC/mode and lost link are safe.
def relay_mode_after(frames):
    cmds = []
    for f in frames:
        cmds += [f'tbreak {label("CONTROL"):#x}', 'run 0' if not cmds else 'run'] + inject(f)
        cmds += ['step']
    cmds += [f'tbreak {label("LP_BTN"):#x}', 'run', dump('RELAY_MODE', 1)]
    out, _ = run(cmds)
    return read(out, 'RELAY_MODE', 1)[0]


link = frame(f'S,1,1,{EPOCH}')
assert relay_mode_after([frame('R,2')]) == 0, 'without an S frame the link is lost: automatic'
assert [relay_mode_after([link, frame(f'R,{m}')]) for m in (0, 1, 2)] == [0, 1, 2]
for bad in ['$R,0*00', frame('R,3'), frame('R,21'), frame('R,')]:
    assert relay_mode_after([link, frame('R,2'), bad]) == 2, bad
print('PASS: R frame sets relay mode; bad CRC, bad modes and lost link are safe')
