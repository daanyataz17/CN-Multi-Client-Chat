"""Multi-client TCP chat/file server. Run: python server.py [host] [port]"""
import logging
import socket
import sys
import threading
from datetime import datetime
from protocol import recv_header, recv_exact, send_header, send_packet, CHUNK_SIZE, MAX_FILE_SIZE

# IPv4 address + TCP port identify the server endpoint. 0.0.0.0 means
# listen on every local interface; clients connect to the server LAN IP.
# The OS completes TCP SYN, SYN-ACK, ACK before accept() returns.
DEFAULT_HOST = "0.0.0.0"  # Listen on all network interfaces for same-Wi-Fi devices.
DEFAULT_PORT = 5000
clients = {}  # username -> {socket, send_lock}
clients_lock = threading.Lock()
running = True

logging.basicConfig(filename="server.log", level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S")


def log_event(message):
    logging.info(message)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def send_to(username, header):
    with clients_lock:
        entry = clients.get(username)
    if not entry:
        return False
    try:
        send_packet(entry["socket"], header, entry["send_lock"])
        return True
    except OSError:
        return False


def broadcast(header, exclude=None):
    with clients_lock:
        targets = [(name, info) for name, info in clients.items() if name != exclude]
    for name, info in targets:
        try:
            send_packet(info["socket"], header, info["send_lock"])
        except OSError:
            log_event(f"Could not deliver packet to {name}")


def user_list():
    with clients_lock:
        return sorted(clients.keys())


def update_users():
    broadcast({"type": "users", "users": user_list()})


def remove_client(username, client_socket):
    removed = False
    with clients_lock:
        current = clients.get(username)
        if current and current["socket"] is client_socket:
            del clients[username]
            removed = True
    try:
        client_socket.close()
    except OSError:
        pass
    if removed:
        log_event(f"{username} disconnected")
        broadcast({"type": "system", "text": f"{username} left the chat"})
        update_users()


def handle_file(sock, sender, header):
    size = header.get("payload_size", 0)
    filename = header.get("filename", "received_file")
    recipient = header.get("to", "*")
    if size <= 0 or size > MAX_FILE_SIZE:
        raise ValueError("File must be between 1 byte and 50 MB")
    # basename strips directory paths supplied by another operating system.
    import os
    filename = os.path.basename(filename.replace('\\', '/')) or "received_file"
    targets = user_list() if recipient == "*" else [recipient]
    targets = [name for name in targets if name != sender]
    target_entries = []
    with clients_lock:
        for name in targets:
            if name in clients:
                target_entries.append((name, clients[name]))
    outgoing = {"type": "file", "from": sender, "filename": filename,
                "file_size": size, "payload_size": size}
    # Hold every recipient's send lock for the complete frame. Otherwise a
    # concurrent chat broadcast could be inserted between file chunks and
    # corrupt the receiver's byte stream. Sorted acquisition avoids deadlocks.
    acquired = []
    try:
        for name, info in sorted(target_entries, key=lambda item: item[0]):
            info["send_lock"].acquire()
            acquired.append(info["send_lock"])
        for name, info in target_entries:
            outgoing["to"] = name
            send_header(info["socket"], outgoing)
        remaining = size
        while remaining:
            chunk = sock.recv(min(CHUNK_SIZE, remaining))
            if not chunk:
                raise ConnectionError("Sender disconnected during file transfer")
            remaining -= len(chunk)
            for name, info in target_entries:
                info["socket"].sendall(chunk)
    except OSError as exc:
        log_event(f"File relay failed: {exc}")
        raise
    finally:
        for lock in reversed(acquired):
            lock.release()
    log_event(f"File '{filename}' ({size} bytes) relayed from {sender} to {targets or 'no recipients'}")


def client_thread(sock, address):
    # One thread per client lets a blocking recv() wait without stopping
    # the accept loop or the handlers serving other connected clients.
    username = None
    try:
        # First application frame must identify the user. TCP connect's
        # three-way handshake has already completed before this point.
        hello = recv_header(sock)
        if hello.get("type") != "hello":
            raise ValueError("First packet must be hello")
        username = str(hello.get("username", "")).strip()
        if not username or len(username) > 20 or any(c.isspace() for c in username):
            send_packet(sock, {"type": "error", "text": "Username must be 1-20 characters with no spaces"})
            return
        with clients_lock:
            duplicate = username in clients
            if not duplicate:
                clients[username] = {"socket": sock, "send_lock": threading.Lock()}
        if duplicate:
            send_packet(sock, {"type": "error", "text": "Username is already in use"})
            return
        send_packet(sock, {"type": "welcome", "text": f"Welcome, {username}"})
        log_event(f"{username} connected from {address[0]}:{address[1]}")
        broadcast({"type": "system", "text": f"{username} joined the chat"}, exclude=username)
        update_users()

        while True:
            header = recv_header(sock)
            kind = header.get("type")
            if kind == "chat":
                text = str(header.get("text", "")).strip()
                if not text:
                    send_to(username, {"type": "error", "text": "Empty messages are not allowed"})
                    continue
                if text.startswith("/pm "):
                    parts = text.split(" ", 2)
                    if len(parts) < 3 or not parts[1] or not parts[2].strip():
                        send_to(username, {"type": "error", "text": "Use /pm username message"})
                        continue
                    target, body = parts[1], parts[2]
                    if send_to(target, {"type": "private", "from": username, "text": body}):
                        send_to(username, {"type": "private", "from": username, "to": target, "text": body})
                        log_event(f"Private message {username} -> {target}")
                    else:
                        send_to(username, {"type": "error", "text": f"User '{target}' is not online"})
                else:
                    broadcast({"type": "chat", "from": username, "text": text})
                    log_event(f"Broadcast message from {username}")
            elif kind == "file":
                handle_file(sock, username, header)
            elif kind == "ping":
                send_to(username, {"type": "pong", "sent_at": header.get("sent_at")})
            elif kind == "quit":
                break
            else:
                send_to(username, {"type": "error", "text": "Unknown packet type"})
    except (ConnectionError, OSError, ValueError, UnicodeError) as exc:
        log_event(f"Client {username or address} error: {exc}")
    finally:
        if username:
            remove_client(username, sock)
        else:
            try:
                sock.close()
            except OSError:
                pass


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HOST
    port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PORT
    # Socket lifecycle: socket -> bind -> listen -> accept -> close.
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((host, port))
        server.listen(20)
        log_event(f"Server listening on {host}:{port}")
        while True:
            client, address = server.accept()
            threading.Thread(target=client_thread, args=(client, address), daemon=True).start()
    except KeyboardInterrupt:
        log_event("Server shutting down")
    finally:
        server.close()
        with clients_lock:
            active = list(clients.values())
            clients.clear()
        for info in active:
            try:
                info["socket"].close()
            except OSError:
                pass


if __name__ == "__main__":
    main()
