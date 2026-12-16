"""Networks: the revision side of the course at learn.shreshthverma.com/networks (Shreshth21/Learn).

Facts are checked against the RFCs, MDN and the AWS and Kubernetes docs listed under each lesson there.
Load balancing, caching, CDN, rate limiting and real-time design go deeper in the HLD building blocks.
"""
from techlib import card, topic

COURSE = 'https://learn.shreshthverma.com/networks/'

BASICS = topic(
    'net-basics', 'URL journey and IP', 'Networks',
    'What happens when you type a URL, layers, IP and subnets, ports, NAT, routing.',
    'PFS',
    [
        ('The journey', [
            'DNS finds the IP → TCP connects → TLS secures → HTTP asks → the browser renders.',
            'On a first visit, three round trips can pass before the first request: DNS, TCP and TLS 1.3. Reused connections and caches skip them.',
            'Envelopes, outside in: Ethernet/Wi-Fi → IP → TCP → TLS → HTTP.',
        ]),
        ('Addresses', [
            'The IP says which machine, the port says which program on it.',
            '/24 = 24 network bits, 8 left for devices = 256 addresses. A bigger slash is a smaller network.',
            'Private ranges: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16.',
        ]),
        ('Getting there', [
            'Same subnet: find the MAC address with ARP and send directly. Otherwise: send to the default gateway.',
            'Routers pick the longest matching prefix; 0.0.0.0/0 is the default route.',
            'NAT rewrites the private address and port to a public one, and remembers the mapping for replies.',
        ]),
    ],
    [
        ('Layer 7 / 4 / 3 / 2', 'HTTP, DNS · TCP, UDP · IP · Ethernet, Wi-Fi.'),
        ('/8 /16 /24 /26 /32', '16.7M · 65,536 · 256 · 64 · 1 address.'),
        ('Usable addresses', 'All minus 2 (network, broadcast). AWS: minus 5.'),
        ('127.0.0.1 vs 0.0.0.0', 'Only this machine · listen on every interface.'),
        ('Ports', '22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 3306 MySQL, 5432 Postgres, 6379 Redis.'),
        ('A TCP connection', 'Source IP + port and destination IP + port, all four.'),
        ('MAC vs IP', 'Next hop on the local network · final destination.'),
        ('IP TTL', 'Drops by 1 at each router; at 0 the packet is dropped, so no endless loops.'),
    ],
    [
        card('What happens when you type a URL and press Enter?',
             'The browser parses the URL, resolves the name through DNS (caches first), opens a TCP connection with a three-way handshake, and does a TLS handshake to verify the certificate and agree on keys. It sends an HTTP GET, which may pass a CDN or load balancer. The server responds, and the browser parses the HTML, fetches CSS, JS and images, then lays out and paints.',
             fu=('What changes with HTTP/3?', 'One QUIC handshake over UDP replaces the separate TCP and TLS handshakes.')),
        card('What do the OSI layers mean in practice?',
             'Mostly vocabulary. Layer 7 is the application (HTTP, DNS), layer 4 is transport between programs (TCP, UDP), layer 3 is IP between computers, layer 2 is the local link (Ethernet, Wi-Fi). A layer 4 load balancer sees only IPs and ports; a layer 7 one reads the HTTP request. The internet itself follows the simpler four-layer TCP/IP model.'),
        card('What does 10.0.1.0/24 mean, and how many addresses does it have?',
             'The first 24 bits (10.0.1) are the network part, and the remaining 8 bits number the devices: 2⁸ = 256 addresses. 254 are usable in an ordinary subnet, because the first is the network address and the last is broadcast. AWS reserves 5, leaving 251.'),
        card('How does a machine send a packet to another one?',
             'It checks whether the destination is in its own subnet. If so, it uses ARP to find the MAC address and sends directly. If not, it sends to the default gateway, and each router forwards it by the longest matching prefix. MAC addresses change at every hop; the destination IP stays the same unless NAT rewrites it.'),
        card('How does NAT work, and why do we need it?',
             'Private addresses aren\'t routed on the public internet, and public IPv4 addresses are scarce. The router replaces the private source address and port with its public address and a chosen port, stores the mapping, and reverses it for replies. Many devices can then share one public address.',
             b=['Side effect: connections started from outside have no mapping, so they need port forwarding.', 'It isn\'t a replacement for a firewall.']),
        card('How can one server handle thousands of clients on port 443?',
             'A TCP connection is identified by four values: source IP, source port, destination IP and destination port. Every client has a different IP or ephemeral port, so each connection is distinct even though the server side is always the same IP and 443.'),
        card('Your app works on the machine but not from another one. What do you check?',
             'Whether it listens on 127.0.0.1, which accepts only local connections; 0.0.0.0 listens on every interface (a classic container bug). Then check the firewall or security group, and the port mapping.'),
    ],
    lessons=[('What happens when you type a URL', COURSE + 'type-a-url'), ('IP, subnets, ports and NAT', COURSE + 'ip-addresses')],
)

DNS = topic(
    'net-dns', 'DNS', 'Networks',
    'Resolver, root, TLD, authoritative servers, record types, TTL and caching, CNAME rules.',
    'PFS',
    [
        ('The lookup', [
            'Local caches → recursive resolver → root → TLD (.com) → authoritative server.',
            'You ask the resolver recursively ("get me the answer"); it asks the others iteratively ("who should I ask next?").',
        ]),
        ('Caching', [
            'Each answer is cached for its TTL. Changes don\'t spread; old answers expire.',
            'Before a move: lower the TTL, wait for the old TTL to pass, then change.',
            '"No such name" (NXDOMAIN) is cached too.',
        ]),
        ('Transport', [
            'UDP port 53, switching to TCP 53 when the answer is too large.',
            'DNS over HTTPS (443) or TLS (853) hides lookups. DNSSEC signs records but doesn\'t hide them.',
        ]),
    ],
    [
        ('A / AAAA', 'Name → IPv4 / IPv6 address.'),
        ('CNAME', 'Name → another name. No other ordinary records allowed beside it.'),
        ('MX / TXT', 'Mail servers · free text, such as proof of ownership.'),
        ('NS / SOA', 'Who is authoritative · zone details. Always at the apex.'),
        ('Recursive resolver', 'Finds and caches answers (8.8.8.8, 1.1.1.1, your provider).'),
        ('Authoritative server', 'Holds the domain\'s real records.'),
        ('dig +trace', 'Shows every step from the root down.'),
    ],
    [
        card('How does a DNS lookup work?',
             'After checking local caches, the client asks a recursive resolver. On a miss, the resolver asks a root server, which points to the .com servers, which point to the domain\'s authoritative servers, which return the record. The answer is cached for its TTL, so most lookups stop at the first or second step.'),
        card('A vs CNAME, and why can\'t the apex have a CNAME?',
             'An A record maps a name to an IPv4 address; a CNAME points to another name. A name with a CNAME can\'t have other ordinary records, and the apex (example.com) always has NS and SOA records. So use an A record there, or the provider\'s ALIAS/flattening feature.'),
        card('You changed a DNS record but some users still reach the old server. Why?',
             'Their browser, OS or resolver still has the old answer cached until its TTL runs out. Lower the TTL well before a planned change, and keep the old server running until it has expired.'),
        card('Does DNS use TCP or UDP?',
             'Mostly UDP on port 53: one small question and answer, no handshake. If the answer is too large, the server marks it truncated and the client retries over TCP 53. Zone transfers use TCP. DNS over HTTPS uses port 443.'),
        card('Can DNS do load balancing and failover?',
             'Yes: return several addresses, the nearest one, or stop returning a dead one. The weakness is caching, since clients keep the old address until the TTL expires (and some keep it longer). So it\'s used to choose a region, with a real load balancer behind it.', co='PF'),
    ],
    lessons=[('DNS', COURSE + 'dns')],
)

TCP = topic(
    'net-tcp-udp', 'TCP and UDP', 'Networks',
    'Handshake, ACKs and retransmission, flow vs congestion control, TIME_WAIT, refused vs timed out, when to use UDP.',
    'PFS',
    [
        ('TCP', [
            'Reliable, ordered byte stream. Every byte is numbered; an ACK names the next byte expected.',
            'Lost data is resent after three duplicate ACKs (fast retransmit) or a timeout.',
            'It has no message boundaries: your protocol must mark them.',
        ]),
        ('Speed', [
            'Flow control protects the receiver (advertised window). Congestion control protects the network (sender\'s estimate).',
            'Slow start: begin small and roughly double each round trip. So new connections are slow, and reuse pays off.',
        ]),
        ('UDP', [
            'Independent datagrams with an 8-byte header: no handshake, order, resending or speed control.',
            'For when late is worse than lost: calls, games. Also DNS, and QUIC, which adds its own reliability.',
        ]),
    ],
    [
        ('Open', 'SYN → SYN-ACK → ACK. One round trip before data.'),
        ('Close', 'FIN → ACK, then FIN → ACK the other way.'),
        ('TIME_WAIT', 'Kept by whoever closes first. 60 s on Linux.'),
        ('RST', 'No such connection, or nothing listening.'),
        ('Connection refused', 'The machine answered; nothing on that port.'),
        ('Connection timed out', 'No answer: firewall, wrong IP, machine down.'),
        ('Header size', 'TCP 20+ bytes · UDP 8 bytes.'),
        ('MSS', '1,500 − 20 (IP) − 20 (TCP) = 1,460 bytes of data.'),
    ],
    [
        card('TCP vs UDP: how do you choose?',
             'TCP connects first, then delivers every byte in order, resending losses and slowing down for congestion: APIs, web pages, databases. UDP just sends datagrams with no guarantees and almost no overhead: live voice and video, games, DNS. Streaming services like YouTube mostly use HTTP over TCP or QUIC, because buffering is fine there.'),
        card('Explain the TCP three-way handshake. Why three?',
             'SYN: the client sends its starting sequence number. SYN-ACK: the server acknowledges it and sends its own. ACK: the client acknowledges that. The third message confirms the client really wants this connection, so an old, delayed SYN can\'t open one by mistake, and both sides know their numbers were received.'),
        card('How does TCP recover from a lost packet?',
             'The receiver keeps acknowledging the next byte it still needs. After three duplicate ACKs the sender resends at once (fast retransmit); with no ACKs at all, it resends after a timeout that grows each time. Later data waits in the receiver\'s buffer, which is head-of-line blocking.'),
        card('Flow control vs congestion control?',
             'Flow control protects the receiver: each ACK advertises how much buffer space is left. Congestion control protects the network: the sender keeps its own window, growing it while things go well and shrinking it on loss. The sender obeys the smaller of the two.'),
        card('What is TIME_WAIT, and when is it a problem?',
             'The side that closes first keeps the socket for a while, to repeat the final ACK if needed and to stop old packets reaching a new connection. It\'s normal. It hurts when a service opens many short outgoing connections and runs out of local ports. Fix it with keep-alive and connection pools.', co='PF'),
        card('Connection refused vs connection timed out?',
             'Refused: the machine replied with RST, so it\'s up but nothing is listening on that port. Timed out: nothing came back, usually a firewall or security group dropping packets, a wrong address, or a dead machine.'),
    ],
    lessons=[('TCP and UDP', COURSE + 'tcp-udp')],
)

HTTP = topic(
    'net-http', 'HTTP essentials', 'Networks',
    'Status codes people mix up, redirects, cookies, Cache-Control and ETag, CORS and preflight.',
    'PFS',
    [
        ('Basics', [
            'Stateless: every request carries its own identity, through a cookie or token.',
            'Safe: only reads (GET, HEAD, OPTIONS). Idempotent: repeating has the same effect (also PUT and DELETE).',
        ]),
        ('Caching', [
            'max-age: reuse without asking. ETag + If-None-Match: ask, and get 304 if unchanged.',
            'no-cache means check before each use. no-store means never keep it.',
            'private keeps personal responses out of CDNs.',
        ]),
        ('CORS', [
            'Origin = scheme + host + port. The browser enforces it, so curl and Postman aren\'t affected.',
            'Preflight (OPTIONS) for PUT, PATCH, DELETE, JSON bodies and headers like Authorization.',
        ]),
    ],
    [
        ('401 vs 403', 'Who are you? · I know, and no.'),
        ('301 / 308', 'Permanent. 301 may turn POST into GET; 308 keeps the method.'),
        ('302 / 307', 'Temporary. Same difference.'),
        ('502 / 503 / 504', 'Bad answer from behind · can\'t handle it now · no answer in time.'),
        ('429', 'Too many requests; may include Retry-After.'),
        ('HttpOnly', 'JavaScript can\'t read the cookie.'),
        ('SameSite', 'Strict, Lax or None (needs Secure). Helps against CSRF.'),
        ('s-maxage', 'max-age for shared caches such as CDNs.'),
    ],
    [
        card('502 vs 503 vs 504?',
             '502: the proxy got an invalid answer from the server behind it (crashed, or closed the connection). 503: the server can\'t handle the request right now (overload, maintenance, no healthy servers). 504: the proxy gave up waiting for the server behind it. For 502 and 504, look at the app, not the proxy.'),
        card('no-cache vs no-store, and what does an ETag do?',
             'no-cache allows storing the response but requires checking with the server before each use. no-store forbids storing it. An ETag labels one version of the content: the browser sends it back in If-None-Match, and the server replies 304 with no body if nothing changed.'),
        card('What is CORS, and why does the call work in Postman but not the browser?',
             'By default a browser doesn\'t let a script read responses from a different origin (scheme, host, port). CORS headers such as Access-Control-Allow-Origin are how the server allows it. Postman isn\'t a browser and doesn\'t enforce this. Fix it on the server, not the client.',
             fu=('Is CORS a security check for the API?', 'No. A simple request may still reach the server and do its work; only reading the response is blocked. You still need authentication and CSRF protection.')),
        card('When does the browser send a preflight?',
             'Before requests that an ordinary form couldn\'t make: methods like PUT, PATCH and DELETE, a JSON content type, or custom headers such as Authorization. It sends OPTIONS asking for permission, and Access-Control-Max-Age lets it remember the answer. With cookies, the server must name the exact origin, not *.'),
        card('How do you make a login cookie safe?',
             'A long random session id, with HttpOnly (scripts can\'t read it), Secure (HTTPS only) and SameSite=Lax or Strict (not sent on most cross-site requests). Add an expiry, and create a new id at login.', co='PF'),
    ],
    lessons=[('HTTP', COURSE + 'http')],
)

TLS = topic(
    'net-tls', 'HTTPS and TLS', 'Networks',
    'What TLS promises, the 1.3 handshake, certificates and chains, forward secrecy, mTLS.',
    'PFS',
    [
        ('Three promises', [
            'Private (encryption), unchanged (integrity), really them (certificate).',
            'Asymmetric crypto proves identity and agrees a key; fast symmetric crypto protects the data.',
        ]),
        ('TLS 1.3 handshake', [
            'Client hello with key share → server hello with key share, certificate, signature → finished + first request.',
            'One round trip (TLS 1.2 needs two). Everything after the server hello is encrypted.',
        ]),
        ('Certificates', [
            'A CA signs "this key belongs to this name". Root → intermediate → your certificate.',
            'The client checks the name, dates, signatures up to a trusted root, and proof of the private key.',
            'The padlock means a private connection to that name, not an honest site.',
        ]),
    ],
    [
        ('Symmetric', 'One shared key, fast: AES.'),
        ('Asymmetric', 'Public + private pair, slow: RSA, elliptic curves.'),
        ('Forward secrecy', 'A stolen server key can\'t decrypt recorded traffic.'),
        ('0-RTT', 'Data in the first message; can be replayed, so only for harmless requests.'),
        ('SNI', 'Site name in the client hello; usually visible.'),
        ('mTLS', 'Both sides show certificates.'),
        ('TLS termination', 'Load balancer decrypts; traffic inside may be plain or re-encrypted.'),
        ('HSTS', 'Tells the browser to always use HTTPS for this site.'),
    ],
    [
        card('Explain the TLS 1.3 handshake.',
             'The client sends supported ciphers and its key share. The server replies with its key share, then, already encrypted, its certificate and a signature over the handshake. The client checks the certificate, both derive the same symmetric keys, and the client sends Finished together with its first request: one round trip.'),
        card('Why does TLS use both asymmetric and symmetric encryption?',
             'Asymmetric methods let strangers prove identity and agree on a key in public, but they\'re slow. Symmetric encryption is very fast but needs a shared key. So the handshake uses the first to set up the second.',
             fu=('Is the data encrypted with the certificate\'s public key?', 'No. In TLS 1.3 the certificate only proves identity. The key comes from the key exchange.')),
        card('How does a browser decide to trust a certificate?',
             'It checks that the name matches, the dates are valid, each signature in the chain is good up to a root CA it already trusts, and the server proves it holds the private key.'),
        card('The site works in Chrome but your Java client fails with a certificate error. Why?',
             'Often the server isn\'t sending its intermediate certificate: browsers can usually fill that in, many clients can\'t. Or it\'s signed by an internal CA that isn\'t in Java\'s trust store. Fix the server\'s chain, or add the CA to the trust store. Never switch verification off.'),
        card('What is mTLS and when would you use it?',
             'In normal TLS only the server proves its identity. With mutual TLS the client presents a certificate too. It\'s used between internal services and with partners, so each side knows exactly who is calling. The hard part is issuing and rotating the certificates, which a service mesh can automate.', co='PF'),
        card('What can someone on the network still see with HTTPS?',
             'The IP addresses, the amount and timing of data, and usually the site\'s name, from DNS or the SNI field. Not the path, headers, cookies or content.', co='PF'),
    ],
    lessons=[('HTTPS and TLS', COURSE + 'https-tls')],
)

VERSIONS = topic(
    'net-http-versions', 'HTTP/1.1, 2 and 3', 'Networks',
    'Keep-alive, multiplexing, head-of-line blocking, QUIC, idle timeouts and connection pools.',
    'PF',
    [
        ('What each fixed', [
            '1.1: connections are reused, but requests take turns on each. Browsers open about six per host.',
            '2: many streams on one TCP connection, binary frames, compressed headers. One lost packet still stalls all of them.',
            '3: runs on QUIC over UDP. Streams are independent, with transport and TLS set up in one round trip.',
        ]),
        ('Connections', [
            'The app\'s idle timeout must be longer than the load balancer\'s, or you get random 502s.',
            'Pool outgoing connections, and set timeouts for borrowing, connecting and reading.',
        ]),
    ],
    [
        ('HTTP/1.1', 'Text, one request at a time per connection.'),
        ('HTTP/2', 'Binary, multiplexed, HPACK, over TCP.'),
        ('HTTP/3', 'Over QUIC and UDP, QPACK, always encrypted.'),
        ('Round trips before a request', 'TCP + TLS 1.2: 3 · TCP + TLS 1.3: 2 · QUIC: 1.'),
        ('ALPN', 'Picks the HTTP version during the TLS handshake.'),
        ('Alt-Svc', 'Header that advertises HTTP/3.'),
        ('Keep-alive', 'HTTP: reuse the connection. TCP: probe whether the peer is alive.'),
    ],
    [
        card('HTTP/1.1 vs HTTP/2 vs HTTP/3?',
             '1.1 reuses connections but handles one request at a time on each. 2 multiplexes many streams over one TCP connection with binary frames and header compression. 3 does the same over QUIC, which runs on UDP, so streams don\'t block each other and the setup takes one round trip. Methods, headers and status codes are the same in all three.'),
        card('What is head-of-line blocking, and which version fixes it?',
             'One slow or lost item holds up everything behind it. HTTP/1.1 has it at the request level. HTTP/2 fixes that, but TCP delivers bytes in order, so a lost packet stalls every stream. HTTP/3 fixes that too, because QUIC tracks each stream separately.'),
        card('HTTP/3 uses UDP. Is it unreliable?',
             'No. QUIC adds its own acknowledgements, resending, congestion control and TLS 1.3 on top of UDP. UDP is only the carrier that existing networks already pass. Where UDP is blocked, browsers use HTTP/2 over TCP.'),
        card('Users see rare, random 502s and the app logs nothing. What could it be?',
             'An idle timeout mismatch: the app closes an idle connection at the moment the load balancer sends a request on it. Make the app\'s keep-alive timeout longer than the balancer\'s idle timeout (60 seconds by default on an AWS ALB).'),
        card('Why use a connection pool for outgoing calls?',
             'It saves the TCP and TLS handshakes and slow start on every call, and limits how many connections you open. Set three timeouts: waiting for a free connection, connecting, and reading. Without them, one slow service can tie up all your threads.', co='PFS'),
    ],
    lessons=[('HTTP/1.1, HTTP/2 and HTTP/3', COURSE + 'http-versions')],
)

REALTIME = topic(
    'net-realtime', 'WebSocket, SSE and gRPC', 'Networks',
    'Choosing between polling, SSE and WebSocket; gRPC, protobuf and its load balancing trap.',
    'PF',
    [
        ('Live updates', [
            'Polling is simplest. SSE: server to browser over plain HTTP, reconnects by itself. WebSocket: both ways, and you handle reconnects.',
            'AI chat replies commonly stream over SSE.',
        ]),
        ('gRPC', [
            'Typed contract (.proto), compact binary messages, HTTP/2, and four call types including streaming.',
            'Good between services. Browsers need gRPC-Web, so public APIs usually stay REST.',
        ]),
    ],
    [
        ('SSE', 'text/event-stream; text only, one direction.'),
        ('WebSocket', 'HTTP Upgrade → 101 Switching Protocols → frames both ways.'),
        ('wss://', 'WebSocket inside TLS.'),
        ('SSE on HTTP/1.1', 'About 6 connections per site, across all tabs.'),
        ('gRPC call types', 'Unary, server streaming, client streaming, bidirectional.'),
        ('grpc-status', 'The real result, in a trailer; HTTP is often 200 even on errors.'),
        ('Protobuf field number', 'The contract. Never reuse one.'),
    ],
    [
        card('SSE vs WebSocket: which would you pick?',
             'SSE when data flows one way (notifications, AI streaming): it\'s plain HTTP, and the browser reconnects and resumes from the last event id. WebSocket when both sides talk often (chat, games, shared editing), accepting that you handle heartbeats, reconnects and scaling.'),
        card('How does a WebSocket connection start?',
             'The client sends an HTTP GET with Upgrade: websocket and a random Sec-WebSocket-Key. The server replies 101 Switching Protocols with an accept value derived from that key. From then on both sides exchange frames over the same connection.'),
        card('Your streamed response arrives all at once at the end. Why?',
             'Something is buffering it, usually a reverse proxy or compression. Turn off buffering for that path (proxy_buffering off in Nginx) and flush after each event.'),
        card('gRPC vs REST: when would you use gRPC?',
             'Between internal services that call each other a lot: a strict contract with generated clients, small binary messages, streaming and deadlines. REST with JSON stays better for public APIs and browsers, and for standard HTTP caching. How much faster gRPC is depends on the workload; if the time goes on the database, it hardly matters.'),
        card('After moving to gRPC, one server gets all the traffic. Why?',
             'gRPC keeps one long-lived HTTP/2 connection and sends many calls over it. A layer 4 balancer (or a plain Kubernetes Service) balances connections, so all calls stay on one server. Use a layer 7 balancer or client-side balancing.'),
    ],
    lessons=[('WebSockets, SSE and gRPC', COURSE + 'realtime-grpc')],
)

EDGE = topic(
    'net-edge', 'Proxies and debugging', 'Networks',
    'Forward vs reverse proxy, L4 vs L7, gateway vs balancer, X-Forwarded-For, finding a slow stage with curl.',
    'PFS',
    [
        ('In front of your app', [
            'Forward proxy: on the client\'s side. Reverse proxy: on the server\'s side.',
            'A load balancer spreads traffic over copies of one service; an API gateway routes to different services and applies auth and limits.',
            'Keep /health light: if it checks the database, one slow database can remove every server.',
        ]),
        ('Debugging order', [
            'Scope first: who, since when, what changed?',
            'Then follow the request: DNS → connect → TLS → status code → app.',
            'If a release caused it, roll back first and investigate after.',
        ]),
    ],
    [
        ('L4 balancer', 'Sees IPs and ports, spreads connections. AWS NLB.'),
        ('L7 balancer', 'Reads HTTP, routes by path or host. AWS ALB.'),
        ('Least connections', 'Better than round robin when request times vary a lot.'),
        ('curl -w', 'time_namelookup, connect, appconnect, starttransfer, total: each counts from the start.'),
        ('High time to first byte', 'The server is slow, not the network.'),
        ('ss -tlnp', 'What is listening, and on which address.'),
        ('ping fails', 'Proves little: many networks block ICMP.'),
        ('p99', '99 of 100 requests are faster. Averages hide the slow ones.'),
    ],
    [
        card('Forward proxy vs reverse proxy?',
             'A forward proxy acts for clients: an office proxy that filters outgoing traffic, so sites see the proxy. A reverse proxy acts for servers: Nginx in front of an app, handling TLS, routing, compression and buffering, so clients see the proxy.'),
        card('Layer 4 vs layer 7 load balancer?',
             'Layer 4 forwards connections using only IPs and ports: fast, and works for any TCP traffic. Layer 7 reads the HTTP request, so it can route by path, host or header, spread single requests, and end TLS.'),
        card('Can you trust X-Forwarded-For?',
             'Only the part your own proxies added, at the right-hand end. Clients can send the header with anything in it. For rate limiting or blocking, use the address added by your trusted proxy.', co='PF'),
        card('An API is slow. How do you find out where the time goes?',
             'Ask who is affected, since when, and what changed. Use curl -w to split the time into DNS, connect, TLS and first byte. If the first byte dominates, it\'s the server: look at p99, traces, slow queries, dependencies and full thread or connection pools. If connect or TLS dominate, it\'s distance, packet loss or connections not being reused.'),
        card('Latency vs bandwidth?',
             'Latency is the time for one trip; bandwidth is how much fits through at once. Small API calls are limited by latency, so more bandwidth doesn\'t help: make fewer round trips or move closer. Large downloads are limited by bandwidth.'),
    ],
    lessons=[('In front of your server', COURSE + 'front-of-server'), ('Debugging a slow or broken site', COURSE + 'debugging')],
)

CLOUD = topic(
    'net-cloud', 'VPC and Kubernetes', 'Networks',
    'Public and private subnets, security groups vs NACLs, PrivateLink vs peering, Services and NetworkPolicy.',
    'PF',
    [
        ('VPC', [
            'Public subnet: its route table has a route to an internet gateway. Private: it doesn\'t.',
            'Load balancers go in public subnets, apps and databases in private ones, across two or more zones.',
            'A NAT gateway lets private machines call out, but nobody can start a connection in.',
        ]),
        ('Connecting', [
            'Peering joins two VPCs: not transitive, ranges can\'t overlap. Transit gateway: a hub for many.',
            'PrivateLink exposes one service as a private IP in your VPC; ranges may overlap.',
        ]),
        ('Kubernetes', [
            'Every pod has its own IP, and pods reach each other without NAT. Pods are replaced, so call a Service by its DNS name.',
            'All pods can talk to each other by default; NetworkPolicy restricts that if the network plugin supports it.',
        ]),
    ],
    [
        ('Security group', 'Around a machine, stateful, allow rules only.'),
        ('Network ACL', 'Around a subnet, stateless, allow and deny, in number order.'),
        ('Source = another SG', 'Database allows the app\'s group, not IP addresses.'),
        ('Gateway endpoint', 'S3 and DynamoDB through the route table; no extra charge.'),
        ('ClusterIP', 'Inside the cluster only. The default.'),
        ('NodePort / LoadBalancer', 'A port on every node (30000–32767) · a cloud balancer.'),
        ('Service DNS', 'name.namespace.svc.cluster.local.'),
        ('Ingress / Gateway API', 'HTTP routing into the cluster; Gateway API is the recommended successor.'),
    ],
    [
        card('What makes a subnet public or private?',
             'Its route table. A public subnet has a route to an internet gateway (and machines there also need a public IP to be reached). A private one doesn\'t; its machines go out through a NAT gateway, and nothing outside can start a connection to them.'),
        card('Security group vs network ACL?',
             'A security group sits around a machine, only has allow rules, and is stateful: replies are allowed automatically. A network ACL covers a whole subnet, has allow and deny rules checked in number order, and is stateless, so return traffic needs its own rule. Most teams rely on security groups.'),
        card('VPC peering vs PrivateLink?',
             'Peering joins two whole networks: address ranges can\'t overlap, and it isn\'t transitive. PrivateLink exposes a single service as a private IP inside your VPC: the consumer starts the connections, ranges can overlap, and traffic stays off the public internet. Banks often use it to reach managed services.', co='F'),
        card('How does one pod call another in Kubernetes?',
             'Through a Service: a stable name and IP in front of changing pods. Cluster DNS resolves http://ai:8000 to the Service\'s address, and traffic is forwarded to one of the ready pods behind it. Calling pod IPs directly breaks when pods are replaced.'),
        card('ClusterIP vs NodePort vs LoadBalancer vs Ingress?',
             'ClusterIP is reachable only inside the cluster. NodePort opens a port on every node. LoadBalancer creates a cloud load balancer, usually one per Service. Ingress, or the newer Gateway API, puts one entry point in front of many Services and routes by host and path.'),
        card('What does a service mesh add, and when is it worth it?',
             'mTLS between services, retries, traffic splitting (send 5% to a new version) and metrics, without changing app code, by passing traffic through proxies. It\'s worth it with many services. For a handful, the extra complexity usually isn\'t.'),
    ],
    lessons=[('Cloud networking', COURSE + 'cloud')],
)

TOPICS = [BASICS, DNS, TCP, HTTP, TLS, VERSIONS, REALTIME, EDGE, CLOUD]
