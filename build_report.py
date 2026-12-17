from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
import os

ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'report')
os.makedirs(OUT,exist_ok=True)
doc=Document()
sec=doc.sections[0]
sec.top_margin=Inches(0.8); sec.bottom_margin=Inches(0.75); sec.left_margin=Inches(1); sec.right_margin=Inches(1)
# Global document typography: 12 pt Times New Roman, 1.5 line spacing.
styles=doc.styles
for stylename in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
    st=styles[stylename]
    st.font.name='Times New Roman'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
styles['Normal'].font.size=Pt(12); styles['Normal'].paragraph_format.line_spacing=1.5
styles['Normal'].paragraph_format.space_after=Pt(5)
for name,size in [('Title',20),('Subtitle',14),('Heading 1',15),('Heading 2',13)]:
    styles[name].font.size=Pt(size); styles[name].font.bold=True
    styles[name].font.color.rgb=RGBColor(0,0,0)
    styles[name]._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')

# Header and page number footer.
header=sec.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=header.add_run('COMPUTER NETWORKS MINI PROJECT'); r.font.name='Times New Roman'; r.font.size=Pt(9)
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
rr=footer.add_run('Page '); rr.font.name='Times New Roman'; rr.font.size=Pt(10)
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)

def shade(cell, fill='D9EAF7'):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
def set_cell(cell,text,bold=False):
    cell.text=''
    p=cell.paragraphs[0]; p.paragraph_format.line_spacing=1.0; p.paragraph_format.space_after=Pt(2)
    r=p.add_run(str(text)); r.font.name='Times New Roman'; r.font.size=Pt(10); r.bold=bold
    cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

def heading(text,level=1): doc.add_heading(text,level=level)
def para(text, boldlead=None):
    p=doc.add_paragraph()
    if boldlead and text.startswith(boldlead):
        p.add_run(boldlead).bold=True; p.add_run(text[len(boldlead):])
    else: p.add_run(text)
    return p
def bullet(text):
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.line_spacing=1.35; p.add_run(text); return p
def numbered(text):
    p=doc.add_paragraph(style='List Number'); p.paragraph_format.line_spacing=1.3; p.add_run(text); return p
def table(headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for i,h in enumerate(headers): set_cell(t.rows[0].cells[i],h,True); shade(t.rows[0].cells[i])
    for row in rows:
        cells=t.add_row().cells
        for i,val in enumerate(row): set_cell(cells[i],val)
    return t
def page(): doc.add_page_break()

# 1 Title page
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before=Pt(35)
r=p.add_run('AMC ENGINEERING COLLEGE'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(18)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(13)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(35)
r=p.add_run('COMPUTER NETWORKS MINI PROJECT REPORT'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(17)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(28)
r=p.add_run('MULTI-CLIENT CHAT AND FILE TRANSFER SYSTEM USING TCP SOCKETS'); r.bold=True; r.font.name='Times New Roman'; r.font.size=Pt(18)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(22)
p.add_run('Submitted in partial fulfilment of the requirements for the Computer Networks course').italic=True
for line in ['[NAME]','USN: [USN]','Semester: [SEMESTER]','Guide: [GUIDE NAME]']:
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(8); p.add_run(line).bold=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(25)
p.add_run('AMC ENGINEERING COLLEGE\nBENGALURU, KARNATAKA\nAcademic Year: 2026–2027').bold=True

# 2 Abstract
page(); heading('ABSTRACT')
para('This project develops a multi-client chat and file transfer application using Python TCP sockets. A central server accepts several clients and creates a separate thread for each user. A Tkinter interface supports public and private messages and file transfers. TCP is used for reliable, ordered delivery. Since TCP is a byte stream, the application defines frames containing a four-byte header length, a JSON header and an optional raw binary payload. Files are streamed in chunks with a 50 MiB limit. The client displays online users, message counts, transferred bytes and heartbeat-based round-trip time. Three simulated clients were used to test broadcasting, private messaging, binary file integrity, duplicate-name rejection and heartbeat response.')
heading('1. INTRODUCTION AND PROBLEM STATEMENT')
heading('1.1 Introduction',2)
para('Computer networks allow devices to exchange information through communication links and protocols. This project applies those ideas to a local-network chat system. One computer runs a server, while other computers run clients that connect using an IPv4 address and TCP port.')
heading('1.2 Problem statement',2)
para('A basic one-to-one socket example does not show how to manage several users, route private messages or transfer files safely. This project addresses these needs with a threaded server, a graphical client and a framed protocol for text and binary data.')
heading('1.3 Scope',2)
para('The application is intended for localhost or a trusted Wi-Fi/LAN. It supports multiple clients, public and private messages, files up to 50 MiB, online-user updates, server logs and simple RTT statistics. It does not provide encryption, authentication or persistent chat history.')



# 4 Objectives
page(); heading('2. OBJECTIVES')
for x in [
 'Create a central TCP server that can accept several client connections at the same time.',
 'Use one handler thread per connected client so one slow client does not block the accept loop.',
 'Build a beginner-friendly Tkinter GUI with a chat display, message input, Send button and online-user list.',
 'Support public broadcast messages and private messages using the command /pm username message.',
 'Transfer binary files to one selected online user or to all other connected users.',
 'Use a length-prefixed application protocol so the receiver can identify packet boundaries over TCP.',
 'Display file-transfer progress and save incoming files in a received directory.',
 'Handle invalid usernames, duplicate usernames, empty messages, server disconnection and file-size errors.',
 'Record server events with timestamps and display message, byte and RTT statistics on the client.',
 'Demonstrate the TCP/IP layers, IP addressing, ports, socket lifecycle and TCP three-way handshake.'
]: bullet(x)
heading('2.1 Expected outcome',2)
para('When the server is running, three or more clients should be able to join using different usernames. A public message should appear on all connected clients, while a private message should appear only to the sender and intended recipient. A selected file should arrive byte-for-byte unchanged at the chosen recipient or recipients. The GUI should show online users and basic network statistics.')

# 5 Concepts
page(); heading('3. COMPUTER NETWORKS CONCEPTS USED')
heading('3.1 Client-server architecture',2)
para('The server is the central program that waits for incoming connections. A client is a program that requests the service. In this project, clients do not connect directly to one another. They send data to the server, and the server forwards the data to the correct client or clients.')
heading('3.2 TCP and UDP',2)
para('TCP is connection-oriented and provides reliable, ordered delivery. It detects lost data and retransmits it. These properties are important for chat and file transfer because missing or reordered bytes could change a message or damage a file. UDP is connectionless and has lower protocol overhead, but it does not guarantee delivery or order. UDP may be suitable for real-time voice where low delay matters more than retransmitting every old packet. This project therefore uses TCP.')
heading('3.3 IP addresses and ports',2)
para('An IP address identifies a network interface. The server listens on an IPv4 address and a port number. The default server bind address is 0.0.0.0, meaning all local IPv4 interfaces, and the default port is TCP 5000. A client on the same computer uses 127.0.0.1, the loopback address. A client on another device uses the server computer private LAN address, for example 192.168.x.x, together with port 5000.')
heading('3.4 TCP three-way handshake',2)
para('Before application data is exchanged, TCP establishes a connection through three control messages: the client sends SYN, the server replies SYN-ACK, and the client replies ACK. The operating system performs this handshake as part of connect() and accept(). The Python application does not manually construct these handshake packets.')
heading('3.5 Socket lifecycle',2)
para('The server creates a socket, binds it to an IP address and port, listens for requests, and accepts each incoming connection. A client creates a socket and calls connect(). Both sides exchange bytes using sendall() and recv(), then close the socket when finished. recv() may return fewer bytes than requested, so the project loops until the complete header or payload has been read.')

# 6 TCP/IP and OSI
page(); heading('4. NETWORK LAYERS AND SOCKET DETAILS')
heading('4.1 TCP/IP and OSI mapping',2)
table(['TCP/IP layer','Related OSI layers','Use in this project'],[
 ('Application','Application, Presentation, Session','Tkinter actions, JSON message types, file names and custom packet format.'),
 ('Transport','Transport','TCP sockets provide reliable, ordered byte delivery between endpoints.'),
 ('Internet','Network','IPv4 addresses identify the server and client network interfaces.'),
 ('Network access','Data Link, Physical','Wi-Fi or Ethernet carries frames and physical signals between devices.')])
heading('4.2 Why framing is necessary',2)
para('TCP does not preserve the boundaries of individual send() calls. A single recv() may return only part of a header, or it may return data from more than one send operation. The protocol solves this by sending a fixed four-byte unsigned integer in network byte order. This integer gives the length of the JSON header. The header contains a payload_size field. The receiver reads exactly that many bytes after the header. For text packets the payload size is zero; for file packets it is the file length.')
heading('4.3 Concurrency and locks',2)
para('Each accepted client is handled by a separate thread. This keeps the server responsive while one client waits for data. A lock protects the shared username-to-socket dictionary. Each client connection also has a send lock so two server threads cannot mix bytes on the same TCP stream. During a file relay, the server holds recipient send locks for the entire file frame, preventing a chat packet from appearing between file chunks.')
heading('4.4 Heartbeat and RTT',2)
para('The client periodically sends a ping packet containing a timestamp. The server replies with pong and returns that timestamp. The client measures elapsed time using a monotonic performance clock. This is a simple round-trip-time estimate for the application exchange, not a full network diagnostic or a one-way latency measurement.')

# 7 Architecture
page(); heading('5. SYSTEM ARCHITECTURE')
para('The system follows a central-server design. Each GUI client owns one TCP connection to the server. The server maintains a dictionary of active usernames and their sockets. A client sends a framed packet to the server. Depending on the packet type, the server broadcasts it, routes it privately, relays a file stream, or responds to a heartbeat.')
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(os.path.join(ROOT,'docs','architecture.png'),width=Inches(6.2))
cap=doc.add_paragraph('Figure 5.1: High-level architecture of the TCP chat and file transfer system'); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER; cap.runs[0].italic=True
heading('5.1 Main components',2)
for x in ['Client GUI: collects user input, displays messages and online users, selects files and shows statistics.','TCP server: accepts connections, starts client threads, routes messages and relays file bytes.','Protocol module: encodes and decodes length-prefixed JSON headers and reads exact byte counts.','Server log: stores timestamped connection, messaging and file-transfer events.','Received directory: stores incoming files on each receiving client computer.']: bullet(x)

# 8 Methodology
page(); heading('6. WORKING METHODOLOGY')
para('The following sequence describes a normal application session:')
for x in ['The user starts server.py. The server creates an IPv4 TCP socket, binds to the configured address and port, and begins listening.','A user starts client.py. The GUI asks for a username, creates a TCP socket and connects to the server.','After the TCP handshake, the client sends a hello packet containing the username.','The server validates the username. If it is invalid or already active, the server sends an error and closes that connection. Otherwise, it registers the client and broadcasts the updated online list.','For a normal message, the server broadcasts the sender and text to connected clients. For /pm username message, it sends the private packet only to the selected user and confirms it to the sender.','For a file, the client sends a file header followed by the exact file bytes. The server validates the size and relays the header and stream to the selected recipient or all other users.','The receiving client reads exactly the declared number of bytes, writes them in binary mode to received/, and updates the progress bar.','Heartbeat ping/pong packets are exchanged periodically. The client calculates and displays the round-trip time.','When a client exits or disconnects, the server removes it from the active list and informs the remaining clients.']:
    numbered(x)
heading('6.1 Flowchart',2)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(os.path.join(ROOT,'docs','flowchart.png'),width=Inches(4.0))
cap=doc.add_paragraph('Figure 6.1: Server-side connection and packet handling flow'); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER; cap.runs[0].italic=True

# 9 Protocol
page(); heading('7. APPLICATION-LAYER PROTOCOL DESIGN')
para('The project defines a small protocol on top of TCP. Each frame has a four-byte header-length prefix, a UTF-8 JSON object, and an optional payload. The four-byte value uses network byte order (big-endian). JSON is used only for control information. File bytes remain binary.')
table(['Field','Size / type','Purpose'],[
 ('Header length','4 bytes, unsigned integer','Number of bytes in the JSON header.'),
 ('Header','UTF-8 JSON object','Packet type, sender, recipient, text, filename and payload size.'),
 ('Payload','0 to 50 MiB','Raw file bytes for file packets; omitted for control packets.')])
heading('7.1 Packet types',2)
table(['Type','Important fields','Meaning'],[
 ('hello','username','First packet from a new client.'),
 ('welcome / error','text','Server accepts the user or reports a problem.'),
 ('users','users[]','Current online username list.'),
 ('chat','text','Public broadcast message.'),
 ('private','from, to, text','Private message routed to one user.'),
 ('file','from, to, filename, payload_size','File header followed by raw binary bytes.'),
 ('ping / pong','sent_at','Heartbeat request and response for RTT.'),
 ('quit','none','Client requests a clean disconnect.')])
heading('7.2 Example header',2)
p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(0.25)
r=p.add_run('{"type":"file","filename":"notes.pdf","to":"bob","payload_size":2048}')
r.font.name='Consolas'; r.font.size=Pt(10)
para('The receiver first reads the four-byte header length, then the complete JSON header, then exactly 2,048 payload bytes. It does not assume that one recv() call returns the whole file.')

# 10 Implementation
page(); heading('8. IMPLEMENTATION')
heading('8.1 protocol.py',2)
para('This module contains send_header(), recv_header(), recv_exact() and send_packet(). send_header() serializes a dictionary as JSON and prefixes its byte length. recv_header() validates the header length and payload size. recv_exact() loops until the requested byte count is received or the connection closes. The maximum accepted file payload is 50 MiB.')
heading('8.2 server.py',2)
para('The server creates a TCP socket, enables address reuse, binds and listens. Each accepted socket is passed to a daemon thread. The client handler expects hello as the first packet, validates the username and registers the socket. Public messages are broadcast. A private message is parsed from the /pm command. File transfers are streamed to recipients while their send locks are held. The logging module records events in server.log with date and time.')
heading('8.3 client.py',2)
para('The client creates the Tkinter window and connects to the server. A background receive thread reads frames and places events into a thread-safe queue. The Tkinter main thread periodically processes that queue and updates widgets. This avoids changing GUI widgets directly from a worker thread. The Send File action opens a file picker, checks the size, asks for a recipient and streams the file in chunks.')
heading('8.4 Important code ideas',2)
para('A separate receive loop is necessary because the GUI must remain responsive while waiting for network data. A send lock protects a connection from concurrent writes. File data is opened with wb on the receiving side so bytes are not changed by text encoding or newline conversion. os.path.basename is used to avoid accepting directory paths embedded in a received filename.')

# 11 snippets
page(); heading('9. IMPLEMENTATION: KEY CODE SNIPPETS')
heading('9.1 Exact-length receive',2)
code='''def recv_exact(sock, size):
    chunks = []
    remaining = size
    while remaining:
        part = sock.recv(min(CHUNK_SIZE, remaining))
        if not part:
            raise ConnectionError("Peer disconnected")
        chunks.append(part)
        remaining -= len(part)
    return b"".join(chunks)'''
p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(0.2); p.paragraph_format.line_spacing=1.0
r=p.add_run(code); r.font.name='Consolas'; r.font.size=Pt(9)
para('This loop is important because TCP is a stream. It keeps receiving until the requested number of bytes is available.')
heading('9.2 Server thread per client',2)
code='''client, address = server.accept()
threading.Thread(
    target=client_thread,
    args=(client, address),
    daemon=True
).start()'''
p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(0.2); p.paragraph_format.line_spacing=1.0
r=p.add_run(code); r.font.name='Consolas'; r.font.size=Pt(9)
para('accept() returns a connected socket and the remote endpoint address. A new thread handles that client while the main server loop continues accepting others.')
heading('9.3 File integrity approach',2)
para('The sender opens the selected file in binary-read mode and transmits fixed-size chunks. The receiver opens a new file in binary-write mode and writes each received chunk. The protocol header declares the total byte count, so the receiver knows exactly when the transfer ends. Automated testing also compared SHA-256 digests of the original and received byte sequences.')

# 12 Results
page(); heading('10. OUTPUT AND RESULTS')
para('The program is designed to show a server terminal and multiple client GUI windows. The following screenshots must be captured from the final run on the student computer. The labelled spaces are intentional placeholders and should be replaced with actual screenshots before submission.')
for title,desc in [
 ('10.1 Server start','[INSERT SCREENSHOT: server terminal showing listening address and port]'),
 ('10.2 Client join','[INSERT SCREENSHOT: two or three client windows and online users panel]'),
 ('10.3 Public broadcast','[INSERT SCREENSHOT: same public message visible on multiple clients]'),
 ('10.4 Private message','[INSERT SCREENSHOT: /pm command and private message visible to intended recipient]'),
 ('10.5 File transfer','[INSERT SCREENSHOT: progress bar and received file inside received/ folder]'),
 ('10.6 Error handling','[INSERT SCREENSHOT: duplicate username rejection or server disconnect notice]')]:
    heading(title,2); p=doc.add_paragraph(desc); p.paragraph_format.left_indent=Inches(0.2); p.runs[0].italic=True
heading('10.7 Automated test summary',2)
para('Three simulated clients connected to the server. The test verified a public broadcast, a private message, a 400,000-byte binary file transfer with matching SHA-256 digest, duplicate username rejection and heartbeat response. All checks passed. GUI screenshots and cross-device Wi-Fi testing remain to be performed on the target machines.')

# 13 Wireshark
page(); heading('11. WIRESHARK ANALYSIS')
para('Wireshark can be used to observe the TCP connection setup and application data exchanged by this project. The capture should be performed on loopback for localhost testing or on the active Wi-Fi/Ethernet interface for two-device testing.')
heading('11.1 Capture on loopback',2)
for x in ['Start the server on the same computer using python server.py.','Open Wireshark and select the loopback capture interface. On Linux this is normally lo. On Windows, install Wireshark with Npcap and select the Npcap Loopback Adapter.','Start capture, then open a client and connect to 127.0.0.1 on TCP port 5000.','Send one short chat message and stop the capture.','Use the display filter tcp.port == 5000. To focus on the handshake, use tcp.port == 5000 and tcp.flags.syn == 1.','Select the initial SYN, SYN-ACK and final ACK packets. Expand Transmission Control Protocol to inspect flags, source port, destination port and sequence/acknowledgment information.','Select a packet containing chat application data. Follow TCP Stream to inspect the JSON header and message content. The data is not encrypted in this project.']:
    numbered(x)
heading('11.2 Screenshots to include',2)
for x in ['Wireshark capture showing SYN, SYN-ACK and ACK for the client connection.','Packet details pane showing TCP flags and source/destination ports.','Follow TCP Stream view showing the framed chat packet or JSON header.','Optional: file packet stream showing the file header and binary payload.']:
    bullet(x)
para('For a two-device test, capture on the server computer Wi-Fi interface and filter by tcp.port == 5000. The three-way handshake may be easier to identify by sorting packets by time and checking the SYN and ACK flags. Avoid sharing captures publicly because this demonstration does not encrypt usernames or chat content.')

# 14 Testing limitations conclusion refs
page(); heading('12. TESTING, LIMITATIONS AND CONCLUSION')
heading('12.1 Test cases',2)
table(['Test / input','Expected result','Actual result','Status'],[
 ('Three clients join with unique names','All clients connect and appear online','Observed in automated socket test','PASS'),
 ('Alice sends public text','Other connected clients receive it','Bob and Cara receive broadcast','PASS'),
 ('Alice sends /pm bob secret','Only Bob receives private message; Alice gets confirmation','Verified in socket test','PASS'),
 ('Send 400,000-byte binary file to Bob','Bob receives identical bytes','SHA-256 digests matched','PASS'),
 ('Second client uses username alice','Duplicate is rejected','Server returned duplicate-name error','PASS'),
 ('Client sends ping','Server replies pong','Pong received','PASS'),
 ('Invalid input / recipient','Clear error, no invalid transfer','Validation implemented; GUI check pending','PENDING'),
 ('Server stopped during session','Client reports disconnection','Disconnect handler implemented; GUI check pending','PENDING')])
heading('12.2 Limitations',2)
for x in ['Traffic is not encrypted, so use only a trusted LAN.','There is no password authentication.','Interrupted transfers must be restarted; resume is not supported.','The server relays all files and can become a bandwidth bottleneck.','Chat history is not persisted after the server stops.','The project targets small LAN demonstrations, not public internet use.']: bullet(x)
heading('12.3 Future scope',2)
para('Future improvements include TLS encryption, password authentication, checksums and resumable transfers. UDP voice can be explored separately for real-time media. A web interface could replace Tkinter using a WebSocket gateway.')
heading('12.4 Conclusion',2)
para('This project combines TCP transport, client-server architecture, threading, application-layer framing, a GUI and binary file transfer. Three-client automated tests verified messaging, private routing, file integrity, duplicate-name handling and heartbeat response. It demonstrates core Computer Networks concepts using Python standard-library components.')
heading('REFERENCES',2)
for x in ['Python Software Foundation, “socket — Low-level networking interface,” Python 3 documentation, https://docs.python.org/3/library/socket.html','Python Software Foundation, “threading — Thread-based parallelism,” Python 3 documentation, https://docs.python.org/3/library/threading.html','Python Software Foundation, “tkinter — Python interface to Tcl/Tk,” Python 3 documentation, https://docs.python.org/3/library/tkinter.html','Python Software Foundation, “logging — Logging facility for Python,” Python 3 documentation, https://docs.python.org/3/library/logging.html','J. Postel, “Transmission Control Protocol,” RFC 793, 1981. Updated by later RFCs. https://www.rfc-editor.org/rfc/rfc793','Wireshark Foundation, “Wireshark User’s Guide,” https://www.wireshark.org/docs/wsug_html_chunked/']:
    bullet(x)

path=os.path.join(OUT,'CN_Mini_Project_Report.docx')
doc.save(path)
print(path)
