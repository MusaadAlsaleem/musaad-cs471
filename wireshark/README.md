# Lab 1 – The Internet Protocols (Wireshark)

## Screenshots

| File | Content |
|------|---------|
| `tcp_handshake.png` | TCP three-way handshake (SYN, SYN-ACK, ACK) with sequence/acknowledgment numbers |
| `tcp_data.png` | Data packets exchanged between client and server (HTTP request/response to neverssl.com) |

### Observations

- **HTTP** (filter `http`): the browser sends `GET / HTTP/1.1` to `neverssl.com`; the server answers `HTTP/1.1 200 OK` with an HTML body.
- **TCP handshake**: client sends `SYN` (Seq=0, relative), server replies `SYN, ACK` (Seq=0, Ack=1), client sends `ACK` (Seq=1, Ack=1). The connection is now established.
- **Data transfer**: every segment carrying data advances the sequence number by its payload length; the receiver ACKs with the next byte it expects.
- **Termination**: one side sends `FIN, ACK`, the other ACKs it and sends its own `FIN, ACK`, which is finally ACKed (four-way close).
- **UDP** (filter `udp`, e.g. DNS / QUIC / streaming): the header only has 4 fields — source port, destination port, length, checksum (8 bytes) — versus TCP's 20+ byte header with sequence/ack numbers, flags, window size, options, etc.

## Part 4 – Comparing TCP and UDP

### Task 1

| | TCP or UDP | Reasons |
|---|---|---|
| **Reliability and Connection Establishment** | **TCP** | TCP is connection-oriented: it sets up a connection with the three-way handshake (SYN, SYN-ACK, ACK) before sending data, acknowledges every segment and retransmits lost ones. UDP is connectionless — it just sends datagrams with no handshake, no ACKs and no retransmission, so delivery is not guaranteed. |
| **Data Integrity and Ordering** | **TCP** | TCP numbers every byte (sequence numbers), so the receiver reorders out-of-order segments, discards duplicates and requests missing data; it also has a mandatory checksum. UDP only has a (optional in IPv4) checksum; datagrams can arrive out of order, duplicated or not at all and UDP does nothing about it. |

### Task 2

| | TCP | UDP |
|---|---|---|
| **Use cases** | Web browsing (HTTP/HTTPS), email (SMTP, IMAP, POP3), file transfer (FTP, SFTP), remote login (SSH), database connections — anything where every byte must arrive correctly and in order. | DNS lookups, live video/audio streaming, VoIP and video calls, online gaming, DHCP, SNMP, QUIC/HTTP3 — applications that prefer speed and low latency and can tolerate (or handle themselves) some lost packets. |
| **Performance** | Slower and heavier: handshake adds round-trip latency, 20–60 byte header, ACKs, retransmissions, flow and congestion control add overhead; a lost segment blocks later data (head-of-line blocking). | Faster and lighter: no handshake, 8-byte header, no ACKs or retransmissions, no congestion control, so lower latency and overhead; supports broadcast/multicast. The price is no delivery or ordering guarantee. |
