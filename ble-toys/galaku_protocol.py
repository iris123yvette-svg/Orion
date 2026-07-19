"""
Galaku/QCPW BLE Protocol Implementation
For KissToy KST-082 and similar devices advertising as "QCPW"

GATT Structure:
  Service: 0x1000
  TX (Write Without Response): 0x1001
  RX (Notify): 0x1002

Protocol: raw data → prepend 0x23 → append checksum → encrypt via KEY_TAB
"""

KEY_TAB = [
    [0, 24, 152, 247, 165, 61, 13, 41, 37, 80, 68, 70],
    [0, 69, 110, 106, 111, 120, 32, 83, 45, 49, 46, 55],
    [0, 101, 120, 32, 84, 111, 121, 115, 10, 142, 157, 163],
    [0, 197, 214, 231, 248, 10, 50, 32, 111, 98, 13, 10],
]


def get_tab_key(r: int, t: int) -> int:
    e = 3 & r
    return KEY_TAB[e][t]


def encrypt(data: list[int]) -> list[int]:
    new_data = [data[0]]
    for i in range(1, len(data)):
        a = get_tab_key(new_data[i - 1], i)
        u = (a ^ data[0] ^ data[i]) + a
        new_data.append(u & 0xFF)
    return new_data


def build_packet(raw_data: list[int]) -> bytes:
    packet = [0x23] + raw_data
    packet.append(sum(packet) & 0xFF)
    encrypted = encrypt(packet)
    return bytes(encrypted)


def cmd_vibrate(speed: int) -> bytes:
    """Single motor vibrate. speed: 0-100 (0 = stop)"""
    speed = max(0, min(100, speed))
    raw = [90, 0, 0, 1, 49, speed, 0, 0, 0, 0]
    return build_packet(raw)


def cmd_vibrate_dual(speed1: int, speed2: int) -> bytes:
    """Dual motor vibrate. speed1, speed2: 0-100"""
    speed1 = max(0, min(100, speed1))
    speed2 = max(0, min(100, speed2))
    raw = [90, 0, 0, 1, 64, 3, speed1, speed2, 0, 0]
    return build_packet(raw)


def cmd_battery() -> bytes:
    """Query battery level"""
    raw = [90, 0, 0, 1, 19, 0, 0, 0, 0, 0]
    return build_packet(raw)


def cmd_stop() -> bytes:
    """Stop all motors"""
    return cmd_vibrate(0)
