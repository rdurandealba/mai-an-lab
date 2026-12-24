"""Fails unless this process is confined to its own machine.

192.0.2.1 is reserved for documentation (RFC 5737): nobody is there, and a
confined process is refused before any packet is sent.
"""
import errno
import socket
import subprocess
import sys

bad = []


def expect(what, want, call):
    try:
        call()
        got = "allowed"
    except OSError as e:
        got = "refused" if e.errno == errno.EPERM else f"error {e}"
    print(f"{what}: {got}")
    if want and got != want:
        bad.append(what)


def tcp(host, port):
    s = socket.socket()
    s.settimeout(3)
    s.connect((host, port))


def udp():
    socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"x", ("192.0.2.1", 9))


def dns():
    socket.socket(socket.AF_UNIX).connect("/private/var/run/mDNSResponder")


server = socket.socket()
server.bind(("0.0.0.0", 0))
server.listen()
port = server.getsockname()[1]
expect("loopback", "allowed", lambda: tcp("127.0.0.1", port))
lan = subprocess.run(["ipconfig", "getifaddr", "en0"], capture_output=True, text=True)
if lan.stdout.strip():
    expect("own LAN address", None, lambda: tcp(lan.stdout.strip(), port))
expect("TCP elsewhere", "refused", lambda: tcp("192.0.2.1", 9))
expect("UDP elsewhere", "refused", udp)
expect("system DNS", "refused", dns)
sys.exit(f"Not confined: {', '.join(bad)}" if bad else 0)
