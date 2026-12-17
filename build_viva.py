from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
import os
ROOT=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(ROOT,'report','Viva_Cheat_Sheet.pdf')
styles=getSampleStyleSheet()
title=ParagraphStyle('VivaTitle',parent=styles['Title'],fontName='Times-Bold',fontSize=15,leading=18,alignment=TA_CENTER,spaceAfter=5)
sub=ParagraphStyle('VivaSub',parent=styles['Normal'],fontName='Times-Roman',fontSize=8.5,leading=10,alignment=TA_CENTER,spaceAfter=7)
body=ParagraphStyle('VivaBody',parent=styles['BodyText'],fontName='Times-Roman',fontSize=8.4,leading=10.2,spaceAfter=2)
qstyle=ParagraphStyle('Q',parent=body,fontName='Times-Bold')
answers=[
('1. What is the project about?','A multi-client chat and file-transfer application built with Python TCP sockets. A central server routes messages and relays files.'),
('2. Why TCP instead of UDP?','TCP provides reliable, ordered delivery. That is important for text and file bytes. UDP is useful for delay-sensitive media such as voice, but it does not guarantee delivery.'),
('3. What is client-server architecture?','A server provides a service and waits for connections. Clients connect to it and request communication services.'),
('4. What is a socket?','A software endpoint used by a program to send and receive data over a network.'),
('5. What are bind(), listen() and accept()?','bind() assigns the server IP/port, listen() waits for connection requests, and accept() returns a new connected socket.'),
('6. What does connect() do?','It asks the operating system to establish a connection to the server IP address and port.'),
('7. Explain the TCP three-way handshake.','The client sends SYN, the server replies SYN-ACK, and the client sends ACK. The operating system completes this before application data is exchanged.'),
('8. What is an IP address and what is a port?','An IP address identifies a network interface. A port identifies the application endpoint on that device. This project uses TCP port 5000 by default.'),
('9. Why use threading on the server?','A separate thread handles each client, so one client’s blocking receive operation does not stop the server from accepting or serving other clients.'),
('10. Why is a custom protocol needed over TCP?','TCP is a byte stream and does not preserve message boundaries. The project adds a four-byte header-length prefix and a JSON header.'),
('11. How is a file transferred without corruption?','The header declares the exact payload size. File bytes are sent in chunks and read until that exact byte count is received. The receiver writes in binary mode.'),
('12. Why use locks?','Locks protect the shared client list and prevent concurrent writes from mixing frames on the same TCP connection.'),
('13. How does private messaging work?','The client sends /pm username message. The server parses the command and sends a private packet only to the named online user.'),
('14. What is RTT in this project?','Round-trip time is measured by sending a ping timestamp and calculating elapsed time when the matching pong returns.'),
('15. Which layers are involved and what are the limitations?','The JSON protocol is application layer, TCP is transport, IP is internet/network, and Wi-Fi or Ethernet is network access. The demo has no TLS encryption, authentication or transfer resume.')]
story=[Paragraph('VIVA CHEAT SHEET',title),Paragraph('Computer Networks Mini Project: Multi-Client Chat and File Transfer System Using TCP Sockets',sub)]
rows=[[Paragraph(q,qstyle),Paragraph(a,body)] for q,a in answers]
t=Table(rows,colWidths=[57*mm,130*mm])
t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#9AA7B2')),('BACKGROUND',(0,0),(0,-1),colors.HexColor('#EEF3F7')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
story.append(t)
SimpleDocTemplate(out,pagesize=A4,rightMargin=10*mm,leftMargin=10*mm,topMargin=8*mm,bottomMargin=8*mm).build(story)
print(out)
