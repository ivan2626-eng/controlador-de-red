import ipaddress
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor


COMMON_PORTS = {
    22: "SSH",
    80: "HTTP",
    443: "HTTPS",
    445: "SMB",
    631: "Impresora",
    8080: "HTTP",
}


def get_local_network():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            local_ip = sock.getsockname()[0]
        return str(ipaddress.ip_network(f"{local_ip}/24", strict=False))
    except OSError:
        return "192.168.1.0/24"


def is_host_up(ip):
    param = "-n" if __import__("os").name == "nt" else "-c"
    try:
        result = subprocess.run(
            ["ping", param, "1", "-w", "1", str(ip)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
            check=False,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def get_hostname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror, socket.timeout, OSError):
        return ""


def get_services(ip):
    found = []
    for port, name in COMMON_PORTS.items():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.25)
            if sock.connect_ex((ip, port)) == 0:
                found.append(name)
    return found


def inspect_host(ip):
    ip = str(ip)
    if not is_host_up(ip):
        return None

    mac = ""
    try:
        from scapy.all import ARP, Ether, srp

        answered, _ = srp(
            Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=ip),
            timeout=1,
            verbose=False,
        )
        if answered:
            mac = answered[0][1].hwsrc
    except Exception:
        pass

    return {
        "ip": ip,
        "mac": mac or "Desconocida",
        "host": get_hostname(ip),
        "services": get_services(ip),
    }


def scan_network(network):
    try:
        network_obj = ipaddress.ip_network(network, strict=False)
    except ValueError as exc:
        raise ValueError(f"Red no valida: {exc}") from exc

    addresses = [ip for ip in network_obj.hosts()]
    if len(addresses) > 4094:
        addresses = addresses[:4094]

    with ThreadPoolExecutor(max_workers=64) as executor:
        results = executor.map(inspect_host, addresses)
    return [device for device in results if device is not None]
