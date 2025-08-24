import socket
import time

def empfang_xg_daten(ip_address: str = "", port: int = 5000):
    """Receive positions from a galvanic test stand.

    When an IP address is provided, the function opens a TCP connection and
    expects newline separated floating point numbers. Each line may contain
    multiple values separated by spaces. Values are interpreted as distances
    in meters. If the connection fails or no address is given, a simulation is
    used instead.
    """
    if not ip_address:
        yield from _simulation()
        return
    try:
        with socket.create_connection((ip_address, port), timeout=5) as sock:
            buffer = b""
            while True:
                chunk = sock.recv(1024)
                if not chunk:
                    break
                buffer += chunk
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    try:
                        werte = [float(x) for x in line.decode().strip().split()]
                    except ValueError:
                        continue
                    yield werte
    except Exception as e:
        print(f"Netzwerkfehler: {e}")
        yield from _simulation()


def _simulation():
    """Fallback generator producing a moving marker over one meter."""
    bildbreite_px = 4480
    dauer_s = 3.0
    geschw_px_s = 2560 / dauer_s
    startzeit = time.time()
    while True:
        verstrichen = time.time() - startzeit
        x_px = (verstrichen * geschw_px_s) % bildbreite_px
        px_per_m = bildbreite_px / 1.0
        x_m = x_px / px_per_m
        yield [x_m]
        time.sleep(0.02)