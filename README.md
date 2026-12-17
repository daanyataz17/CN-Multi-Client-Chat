# Multi-Client Chat and File Transfer System Using TCP Sockets

A Python 3 client-server networking mini-project. It uses only the standard library (`socket`, `threading`, `tkinter`, `os`, `datetime`, `logging`, and supporting standard modules). No pip installation is required.

## Requirements
- Python 3.8 or later (Python 3.10+ recommended)
- Tkinter (normally included with Windows Python; on some Linux distributions install the OS package `python3-tk`)
- Devices must be on the same Wi-Fi/LAN for device-to-device use.

## Run on one computer
1. Open a terminal in this folder.
2. Start the server: `python server.py`
3. Open two or more additional terminals and run: `python client.py`
4. Enter a different username in each client.

On some systems use `python3` instead of `python`.

## Run across two devices on the same Wi-Fi
1. Start `python server.py` on the computer acting as server.
2. Find that computer's private LAN IPv4 address (Windows: `ipconfig`; Linux: `ip addr`).
3. Allow Python/server port TCP 5000 through the server computer's firewall on the private network.
4. On the other device, run `python client.py SERVER_LAN_IP 5000`, replacing the example with the server's actual address.
5. Do not expose port 5000 to the public internet. This student project does not encrypt traffic.

The server binds to `0.0.0.0:5000`; clients default to `127.0.0.1:5000` for localhost. A custom port can be supplied to both programs.

## Features
- Multiple clients, one server-side thread per client
- Public broadcast and `/pm username message` private messages
- Online-user list
- File transfer to one online user or `*` (all other online users), maximum 50 MiB
- Files saved in the client's `received/` directory
- Transfer progress bar, message counters, byte counter and heartbeat RTT
- Timestamped server events in `server.log`

## Protocol
Each frame is a 4-byte network-order header length, UTF-8 JSON header, then exactly `payload_size` bytes. File data is streamed in 64 KiB chunks. TCP is a stream, so the receiver loops until the complete header and payload are read. A send lock prevents concurrent frames from interleaving on one connection.

## Commands
- Public message: type normally and press Enter or Send.
- Private message: `/pm username your message`
- File: click **Send File**, select a file, then enter a username or `*`.

## Screenshots for the report
Capture: (1) server terminal after start, (2) two or three clients joined and online list, (3) broadcast visible on clients, (4) private message, (5) file sent and received with `received/` folder visible, (6) duplicate username or server-disconnect error, and (7) Wireshark TCP handshake and application data.

## Known limitations
No TLS encryption or authentication; no resume/retry for interrupted file transfers; files are held in a single transfer stream and capped at 50 MiB; no persistent chat history; no voice/video. Use only on a trusted LAN for demonstration.

## Run the automated integration tests
From the project root, run:

```bash
python -m py_compile server.py client.py protocol.py tests/test_integration.py
python tests/test_integration.py
```

The integration test starts its own temporary server and uses three simulated clients. It checks public broadcast, private messaging, a binary file transfer with SHA-256 comparison, duplicate usernames and heartbeat response.

## Wireshark quick check
Start a localhost server and client, capture on the loopback interface, and use `tcp.port == 5000`. To isolate SYN packets, use `tcp.port == 5000 and tcp.flags.syn == 1`. On Linux select `lo`; on Windows select the Npcap Loopback Adapter. Use **Follow → TCP Stream** to inspect the unencrypted application header and chat data.
