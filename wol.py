import socket


def normalize_mac(mac):
    value = mac.strip().replace("-", ":").replace(".", ":")
    if len(value) == 12 and ":" not in value:
        value = ":".join(value[index:index + 2] for index in range(0, 12, 2))
    parts = value.split(":")
    if len(parts) != 6:
        raise ValueError("La dirección MAC no tiene un formato válido.")
    try:
        bytes.fromhex("".join(parts))
    except ValueError as exc:
        raise ValueError("La dirección MAC no tiene un formato válido.") from exc
    return "".join(parts).upper()


def send_wol(mac, broadcast="255.255.255.255", port=9):
    mac_bytes = bytes.fromhex(normalize_mac(mac))
    packet = b"\xff" * 6 + mac_bytes * 16
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(packet, (broadcast, port))
