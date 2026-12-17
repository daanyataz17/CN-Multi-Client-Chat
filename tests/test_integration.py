"""Standard-library integration tests. Run from the project root:
python tests/test_integration.py
"""
import hashlib
import os
import socket
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from protocol import send_packet, send_header, recv_header, CHUNK_SIZE


class ChatIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        cls.port = probe.getsockname()[1]
        probe.close()
        cls.server = subprocess.Popen(
            [sys.executable, os.path.join(ROOT, "server.py"), "127.0.0.1", str(cls.port)],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        for _ in range(50):
            try:
                test_socket = socket.create_connection(("127.0.0.1", cls.port), timeout=0.1)
                test_socket.close()
                break
            except OSError:
                time.sleep(0.1)
        cls.clients = {}
        for username in ("alice", "bob", "cara"):
            sock = socket.create_connection(("127.0.0.1", cls.port), timeout=3)
            send_packet(sock, {"type": "hello", "username": username})
            welcome = recv_header(sock)
            if welcome.get("type") != "welcome":
                raise AssertionError(f"Could not register {username}: {welcome}")
            cls.clients[username] = sock

    @classmethod
    def tearDownClass(cls):
        for sock in cls.clients.values():
            try:
                sock.close()
            except OSError:
                pass
        cls.server.terminate()
        cls.server.wait(timeout=3)

    def receive_type(self, sock, packet_type, timeout=4):
        sock.settimeout(timeout)
        while True:
            packet = recv_header(sock)
            if packet.get("type") == packet_type:
                return packet

    def test_broadcast(self):
        send_packet(self.clients["alice"], {"type": "chat", "text": "hello group"})
        packet = self.receive_type(self.clients["bob"], "chat")
        self.assertEqual(packet["text"], "hello group")
        self.assertEqual(packet["from"], "alice")

    def test_private_message(self):
        send_packet(self.clients["alice"], {"type": "chat", "text": "/pm bob secret note"})
        packet = self.receive_type(self.clients["bob"], "private")
        self.assertEqual(packet["text"], "secret note")
        self.assertEqual(packet["from"], "alice")

    def test_file_integrity(self):
        payload = os.urandom(400_000)
        sender = self.clients["alice"]
        send_header(sender, {"type": "file", "filename": "integration.bin", "to": "bob",
                             "file_size": len(payload), "payload_size": len(payload)})
        for offset in range(0, len(payload), CHUNK_SIZE):
            sender.sendall(payload[offset:offset + CHUNK_SIZE])
        header = self.receive_type(self.clients["bob"], "file")
        received = bytearray()
        remaining = header["payload_size"]
        while remaining:
            chunk = self.clients["bob"].recv(min(CHUNK_SIZE, remaining))
            self.assertTrue(chunk)
            received.extend(chunk)
            remaining -= len(chunk)
        self.assertEqual(hashlib.sha256(payload).digest(), hashlib.sha256(received).digest())

    def test_duplicate_username(self):
        duplicate = socket.create_connection(("127.0.0.1", self.port), timeout=3)
        try:
            send_packet(duplicate, {"type": "hello", "username": "alice"})
            response = recv_header(duplicate)
            self.assertEqual(response.get("type"), "error")
        finally:
            duplicate.close()

    def test_heartbeat(self):
        send_packet(self.clients["cara"], {"type": "ping", "sent_at": 123.0})
        response = self.receive_type(self.clients["cara"], "pong")
        self.assertEqual(response.get("sent_at"), 123.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
