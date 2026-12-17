"""Tkinter TCP chat client. Run: python client.py [server_ip] [port]"""
import os
import queue
import socket
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from protocol import send_header, send_packet, recv_header, recv_exact, CHUNK_SIZE, MAX_FILE_SIZE

# 127.0.0.1 is IPv4 loopback. For another device, pass the server LAN IP.
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000


class ChatClient:
    def __init__(self, root, host, port):
        self.root = root
        self.host, self.port = host, port
        self.sock = None
        self.username = None
        self.send_lock = threading.Lock()
        self.events = queue.Queue()
        self.running = False
        self.messages_sent = 0
        self.messages_received = 0
        self.bytes_transferred = 0
        self.last_ping = None
        self.rtt_ms = None
        self.root.title("TCP Multi-Client Chat and File Transfer")
        self.root.geometry("850x560")
        self.build_gui()
        self.root.after(100, self.process_events)
        self.root.after(1000, self.heartbeat)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.connect()

    def build_gui(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="both", expand=True)
        left = ttk.Frame(top)
        left.pack(side="left", fill="both", expand=True)
        right = ttk.Frame(top, padding=(10, 0))
        right.pack(side="right", fill="y")
        self.chat = tk.Text(left, state="disabled", wrap="word", height=25)
        self.chat.pack(fill="both", expand=True)
        compose = ttk.Frame(left, padding=(0, 8))
        compose.pack(fill="x")
        self.message = ttk.Entry(compose)
        self.message.pack(side="left", fill="x", expand=True)
        self.message.bind("<Return>", lambda event: self.send_message())
        ttk.Button(compose, text="Send", command=self.send_message).pack(side="left", padx=5)
        ttk.Button(compose, text="Send File", command=self.choose_file).pack(side="left")
        ttk.Label(right, text="Online users").pack(anchor="w")
        self.users = tk.Listbox(right, width=22, height=15)
        self.users.pack(fill="x", pady=(4, 12))
        ttk.Label(right, text="Network statistics").pack(anchor="w")
        self.stats = tk.StringVar(value="Messages sent: 0\nMessages received: 0\nBytes transferred: 0\nPing/RTT: --")
        ttk.Label(right, textvariable=self.stats, justify="left").pack(anchor="w", pady=5)
        self.progress = ttk.Progressbar(right, length=180, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=8)
        self.status = tk.StringVar(value="Connecting...")
        ttk.Label(self.root, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    def add_text(self, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def connect(self):
        self.username = simpledialog.askstring("Username", "Choose a username (1-20 characters, no spaces):", parent=self.root)
        if not self.username:
            self.root.destroy()
            return
        self.username = self.username.strip()
        try:
            # Client socket lifecycle: socket -> connect -> send/recv -> close.
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            send_packet(self.sock, {"type": "hello", "username": self.username}, self.send_lock)
            self.running = True
            threading.Thread(target=self.receive_loop, daemon=True).start()
        except OSError as exc:
            messagebox.showerror("Connection failed", f"Could not connect to {self.host}:{self.port}\n{exc}")
            self.root.destroy()

    def receive_loop(self):
        try:
            while self.running:
                header = recv_header(self.sock)
                kind = header.get("type")
                if kind == "file":
                    self.receive_file(header)
                else:
                    self.events.put(("packet", header))
        except (OSError, ConnectionError, ValueError) as exc:
            if self.running:
                self.events.put(("disconnect", str(exc)))

    def receive_file(self, header):
        size = header["payload_size"]
        if size <= 0 or size > MAX_FILE_SIZE:
            raise ValueError("Invalid incoming file size")
        os.makedirs("received", exist_ok=True)
        filename = os.path.basename(header.get("filename", "received_file").replace('\\', '/'))
        # Avoid overwriting an existing file.
        path = os.path.join("received", filename)
        base, ext = os.path.splitext(path)
        counter = 1
        while os.path.exists(path):
            path = f"{base}_{counter}{ext}"
            counter += 1
        remaining = size
        received = 0
        with open(path, "wb") as output:
            while remaining:
                chunk = self.sock.recv(min(CHUNK_SIZE, remaining))
                if not chunk:
                    raise ConnectionError("Disconnected while receiving file")
                output.write(chunk)
                received += len(chunk)
                remaining -= len(chunk)
                self.events.put(("progress", int(received * 100 / size)))
        self.events.put(("file_received", (header.get("from", "Unknown"), path, size)))

    def send_message(self):
        text = self.message.get().strip()
        if not text:
            return
        try:
            send_packet(self.sock, {"type": "chat", "text": text}, self.send_lock)
            self.messages_sent += 1
            self.message.delete(0, "end")
            self.update_stats()
        except OSError as exc:
            self.add_text(f"[Error] Message not sent: {exc}")

    def choose_file(self):
        path = filedialog.askopenfilename(parent=self.root)
        if not path:
            return
        size = os.path.getsize(path)
        if size <= 0 or size > MAX_FILE_SIZE:
            messagebox.showerror("File size", "Choose a non-empty file of at most 50 MiB.")
            return
        online = list(self.users.get(0, "end"))
        if not online:
            messagebox.showerror("No users", "There are no online recipients.")
            return
        choice = simpledialog.askstring("File recipient", "Enter an online username, or * for everyone:", initialvalue="*", parent=self.root)
        if not choice:
            return
        if choice == self.username:
            messagebox.showerror("Recipient", "Choose another user. You cannot send a file to yourself.")
            return
        if choice != "*" and choice not in online:
            messagebox.showerror("Recipient", "That user is not in the online list.")
            return
        threading.Thread(target=self.send_file, args=(path, choice), daemon=True).start()

    def send_file(self, path, recipient):
        try:
            size = os.path.getsize(path)
            header = {"type": "file", "filename": os.path.basename(path), "to": recipient, "file_size": size, "payload_size": size}
            # Header and payload share the send lock so chat frames cannot
            # interleave with file bytes on the same TCP connection.
            with self.send_lock:
                send_header(self.sock, header)
                sent = 0
                with open(path, "rb") as source:
                    while True:
                        chunk = source.read(CHUNK_SIZE)
                        if not chunk:
                            break
                        self.sock.sendall(chunk)
                        sent += len(chunk)
                        self.events.put(("progress", int(sent * 100 / size)))
            self.bytes_transferred += size
            self.events.put(("notice", f"File sent: {os.path.basename(path)} to {recipient}"))
            self.events.put(("stats", None))
        except (OSError, ValueError) as exc:
            self.events.put(("notice", f"File transfer failed: {exc}"))

    def heartbeat(self):
        if self.running and self.sock:
            self.last_ping = time.perf_counter()
            try:
                send_packet(self.sock, {"type": "ping", "sent_at": self.last_ping}, self.send_lock)
            except OSError:
                pass
        self.root.after(3000, self.heartbeat)

    def update_stats(self):
        self.stats.set(f"Messages sent: {self.messages_sent}\nMessages received: {self.messages_received}\nBytes transferred: {self.bytes_transferred}\nPing/RTT: {self.rtt_ms if self.rtt_ms is not None else '--'} ms")

    def process_events(self):
        try:
            while True:
                event, data = self.events.get_nowait()
                if event == "packet":
                    kind = data.get("type")
                    if kind == "welcome":
                        self.status.set(f"Connected as {self.username} | {self.host}:{self.port}")
                        self.add_text(data.get("text", "Connected"))
                    elif kind == "users":
                        self.users.delete(0, "end")
                        for name in data.get("users", []):
                            self.users.insert("end", name)
                    elif kind == "chat":
                        self.messages_received += 1
                        self.add_text(f"{data.get('from')}: {data.get('text')}")
                    elif kind == "private":
                        self.messages_received += 1
                        self.add_text(f"[Private] {data.get('from')} -> {data.get('to', self.username)}: {data.get('text')}")
                    elif kind == "system":
                        self.add_text(f"[System] {data.get('text')}")
                    elif kind == "error":
                        self.add_text(f"[Error] {data.get('text')}")
                    elif kind == "pong" and isinstance(data.get("sent_at"), (int, float)):
                        # Use the timestamp echoed by this exact pong, not the
                        # most recent ping (several heartbeats may be in flight).
                        self.rtt_ms = round((time.perf_counter() - data["sent_at"]) * 1000, 2)
                    self.update_stats()
                elif event == "progress":
                    self.progress["value"] = data
                elif event == "file_received":
                    sender, path, size = data
                    self.bytes_transferred += size
                    self.add_text(f"[File] Received {os.path.basename(path)} from {sender} ({size} bytes), saved to {path}")
                    self.update_stats()
                    self.progress["value"] = 0
                elif event == "notice":
                    self.add_text(f"[File] {data}")
                elif event == "stats":
                    self.update_stats()
                elif event == "disconnect":
                    self.status.set("Disconnected from server")
                    self.add_text(f"[Connection lost] {data}")
                    self.running = False
        except queue.Empty:
            pass
        if self.root.winfo_exists():
            self.root.after(100, self.process_events)

    def close(self):
        self.running = False
        if self.sock:
            try:
                send_packet(self.sock, {"type": "quit"}, self.send_lock)
            except OSError:
                pass
            try:
                self.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.sock.close()
        self.root.destroy()


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HOST
    port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PORT
    root = tk.Tk()
    ChatClient(root, host, port)
    root.mainloop()


if __name__ == "__main__":
    main()
