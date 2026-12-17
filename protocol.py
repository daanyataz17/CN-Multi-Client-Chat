"""Application-layer framing for the CN chat project.

CN mapping: Tkinter and this JSON protocol are application-layer functions;
TCP provides transport, IP provides network addressing/routing, and Wi-Fi or
Ethernet carries link/physical bits. TCP is chosen over UDP because chat and
file transfer need ordered, reliable delivery and retransmission. UDP is useful
for delay-sensitive voice, but lost or reordered file bytes are unacceptable.

TCP is a byte stream, so this module adds message boundaries. Every frame is:
4-byte unsigned header length, UTF-8 JSON header, then payload_size raw bytes.
File payloads are streamed in chunks by sender/server/receiver; they are not
converted to text. This is an application-layer protocol over TCP.
"""
import json
import struct

HEADER_LENGTH_SIZE = 4
MAX_HEADER_SIZE = 64 * 1024
CHUNK_SIZE = 64 * 1024
MAX_FILE_SIZE = 50 * 1024 * 1024


def send_header(sock, header, lock=None):
    """Send only the framed JSON header. Caller sends payload afterwards."""
    data = json.dumps(header, separators=(",", ":")).encode("utf-8")
    if len(data) > MAX_HEADER_SIZE:
        raise ValueError("Header is too large")
    packet = struct.pack("!I", len(data)) + data
    if lock:
        with lock:
            sock.sendall(packet)
    else:
        sock.sendall(packet)


def recv_exact(sock, size):
    """Read exactly size bytes; EOF means the peer disconnected."""
    chunks = []
    remaining = size
    while remaining:
        part = sock.recv(min(CHUNK_SIZE, remaining))
        if not part:
            raise ConnectionError("Peer disconnected during a message")
        chunks.append(part)
        remaining -= len(part)
    return b"".join(chunks)


def recv_header(sock):
    raw_size = recv_exact(sock, HEADER_LENGTH_SIZE)
    header_size = struct.unpack("!I", raw_size)[0]
    if not 1 <= header_size <= MAX_HEADER_SIZE:
        raise ValueError("Invalid header length")
    header = json.loads(recv_exact(sock, header_size).decode("utf-8"))
    if not isinstance(header, dict):
        raise ValueError("Header must be a JSON object")
    payload_size = header.get("payload_size", 0)
    if not isinstance(payload_size, int) or payload_size < 0 or payload_size > MAX_FILE_SIZE:
        raise ValueError("Invalid payload size")
    return header


def send_packet(sock, header, lock=None):
    header = dict(header)
    header["payload_size"] = 0
    send_header(sock, header, lock)
