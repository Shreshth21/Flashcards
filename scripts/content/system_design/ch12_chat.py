"""Chapter 12: Design a Chat System (design chapter)."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 60_000_000
MSGS = 40
MSG_BYTES = 120
CONN_PER_SERVER = 100_000
msg_s = DAU * MSGS / 86_400
store_tb_year = DAU * MSGS * MSG_BYTES * 365 / 1e12
servers = DAU * 0.5 / CONN_PER_SERVER  # half online at peak

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: 1:1 message
N1 = [node('ana', 'Ana', L, 40, 'client'), node('cs1', 'Chat server 1', L, 150), node('kv', 'Message store', R, 150, 'db', w=116),
      node('q', 'Ben\'s sync queue', L, 260, 'cache', w=124), node('cs2', 'Chat server 2', L, 370), node('ben', 'Ben', R, 370, 'client')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'ana', 'cs1'), H(2, 'cs1', 'kv'), H(3, 'cs1', 'q'), H(4, 'q', 'cs2'), H(5, 'cs2', 'ben'), H(6, 'cs1', 'ana', reply=True),
], 'Ana → Ben',
    'Ana and Ben each hold a WebSocket to a chat server (found via service discovery). Stateless HTTP services handle login, profiles and groups separately.',
    ['Ana sends "running 5 min late" over her WebSocket to chat server 1.',
     'The server gives it a message id (unique and increasing within the chat) and saves it in the key-value message store.',
     'It puts the message on Ben\'s sync queue.',
     'Chat server 2, which holds Ben\'s connection, takes it off the queue.',
     'It pushes the message down Ben\'s open WebSocket. (If Ben were offline, a push notification would go out instead.)',
     'Ana\'s app gets an acknowledgement and shows the message as sent.'])
d_msg = diagram('one-to-one', 'Sending a 1:1 message', 'Ana → Ben, both online', S1)

# ---------------------------------------------------------------- diagram 2: multi-device sync
S2 = Steps()
dev = {'Ben\'s phone': 1904, 'Ben\'s laptop': 1899}
store = [1900, 1901, 1902, 1903, 1904]
S2.add('Each of Ben\'s devices remembers cur_max_message_id: the newest message id it has. The store has ids up to 1904.',
       mp('devices', [(k, f'max id {v}') for k, v in dev.items()]), text('store', ', '.join(map(str, store))))
store += [1905, 1906, 1907]
S2.add('Three new messages arrive (1905–1907) while the laptop is closed. The phone is online and receives them over its WebSocket.',
       mp('devices', [('Ben\'s phone', 'max id 1907'), ('Ben\'s laptop', 'max id 1899')], {'Ben\'s phone': 'good'}), text('store', ', '.join(map(str, store))))
S2.add('Ben opens the laptop. It asks for messages with id > 1899 in each chat.',
       mp('devices', [('Ben\'s phone', 'max id 1907'), ('Ben\'s laptop', 'max id 1899')], {'Ben\'s laptop': 'active'}), text('query', 'WHERE chat = ana-ben AND id > 1899'))
S2.add('It gets 1900–1907 and updates its max to 1907. Both devices now match, with no per-device copies of messages needed.',
       mp('devices', [('Ben\'s phone', 'max id 1907'), ('Ben\'s laptop', 'max id 1907')], {'Ben\'s phone': 'good', 'Ben\'s laptop': 'good'}))
d_sync = diagram('sync', 'Syncing several devices', 'Ben\'s phone and laptop', S2)

# ---------------------------------------------------------------- diagram 3: presence heartbeats
S3 = Steps()
S3.add('Presence: the client sends a heartbeat every 5 s over its connection. The presence server marks a user offline only after 30 s with no heartbeat.',
       mp('Ana', [('last heartbeat', 't = 0 s'), ('status', 'online')], {'status': 'good'}))
for t in (5, 10):
    S3.add(f't = {t} s: heartbeat received. Still online.', mp('Ana', [('last heartbeat', f't = {t} s'), ('status', 'online')], {'status': 'good'}))
S3.add('t = 12 s: Ana\'s train enters a tunnel and the connection drops. No offline flag yet: short blips are common.',
       mp('Ana', [('last heartbeat', 't = 10 s'), ('status', 'online (waiting)')], {'status': 'compare'}))
S3.add('t = 18 s: back online, heartbeat resumes. Friends never saw her flicker offline.',
       mp('Ana', [('last heartbeat', 't = 18 s'), ('status', 'online')], {'status': 'good'}))
S3.add('Only after 30 s of silence is she marked offline. Status changes go to friends through pub/sub channels (fine for small friend lists; large groups fetch on demand).',
       mp('Ana', [('last heartbeat', 't = 18 s'), ('status', 'offline at t = 48 s, if silent')], {'status': 'bad'}))
d_presence = diagram('presence', 'Presence with heartbeats', 'heartbeat every 5 s, timeout 30 s', S3)

chapter = {
    'slug': 'chat-system', 'title': 'Design a Chat System', 'kind': 'design',
    'blurb': 'Real-time 1:1 and small group chat: persistent connections, a key-value message store, multi-device sync and presence.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['1:1 and small group chat (say up to 100 people), online presence, multi-device support, push notifications when offline, stored history.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users × {MSGS} messages ≈ {msg_s:,.0f} messages/s.',
                     f'~{MSG_BYTES} bytes each ≈ {store_tb_year:,.0f} TB of messages a year.',
                     f'Half the users connected at peak, ~{CONN_PER_SERVER:,} connections per server → ≈ {servers:,.0f} chat servers.']},
        {'heading': 'The core design',
         'bullets': ['Clients keep a WebSocket to a stateful chat server (chosen by service discovery, e.g. ZooKeeper).', 'Stateless HTTP services for login, profiles, groups.',
                     'Messages in a key-value store (huge volume, simple access by chat + id); per-chat increasing message ids.', 'Sync queues per recipient; push notifications when offline.']},
        {'heading': 'Hard parts', 'bullets': ['Multi-device sync via each device\'s latest message id.', 'Presence via heartbeats with a timeout.', 'Server failures: clients reconnect to another server.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'How can a server push messages to a client? Compare the options.',
         'a': 'Polling (client asks repeatedly: wasteful), long polling (request held open until data or timeout: better, but awkward with many servers), WebSocket (one persistent two-way connection: the usual choice).'},
        {'id': 'c02', 'q': 'Which parts of a chat system are stateful, and which are stateless?',
         'a': 'Chat servers are stateful: each holds open WebSocket connections. Login, profiles, groups and service discovery are ordinary stateless HTTP services behind a load balancer.', 'diagram': 'one-to-one'},
        {'id': 'c03', 'q': 'Why a key-value store for messages?',
         'a': 'Volume is huge, access is simple (recent messages of one chat), and recent data is read far more than old data. Key-value stores (HBase, Cassandra) scale horizontally with low latency.'},
        {'id': 'c04', 'q': 'How are message ids generated, and why must they be ordered?',
         'a': 'Clients display messages in id order, so ids must be unique and increase within a chat. Use a per-chat sequence (local to the chat) or a Snowflake-style generator.', 'diagram': 'one-to-one'},
        {'id': 'c05', 'q': 'Walk through sending a 1:1 message.',
         'a': 'Sender\'s chat server assigns an id, saves the message, and puts it on the recipient\'s sync queue; the recipient\'s chat server delivers it over the WebSocket, or a push notification goes out if they are offline.', 'diagram': 'one-to-one'},
        {'id': 'c06', 'q': 'How do several devices of one user stay in sync?',
         'a': 'Each device stores the newest message id it has (cur_max_message_id) and fetches messages with a larger id when it connects.', 'diagram': 'sync'},
        {'id': 'c07', 'q': 'How do small group messages get delivered?',
         'a': 'The message is copied into each member\'s sync queue (an inbox per user). Simple for small groups; too expensive for huge groups.'},
        {'id': 'c08', 'q': 'How does online presence work without flickering?',
         'a': 'Clients send heartbeats every few seconds; a user is marked offline only if no heartbeat arrives within a timeout, so short network blips do not show.', 'diagram': 'presence'},
        {'id': 'c09', 'q': 'How do friends learn that someone went online or offline?',
         'a': 'Publish/subscribe: each user has a channel; friends subscribe. Works for small friend lists; large groups fetch presence when opened.', 'diagram': 'presence'},
        {'id': 'c10', 'q': 'What happens when a chat server crashes?',
         'a': 'Its clients lose their WebSockets, ask service discovery for another server, reconnect, and sync missed messages by message id.'},
    ],
    'design': {
        'prompt': 'Design a chat app like WhatsApp or Messenger.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Features and numbers.',
             'bullets': ['1:1 and small group chat (≤ 100), text only, online indicator, multiple devices, push when offline, keep history.',
                         f'{DAU // 1_000_000}M DAU; ≈ {msg_s:,.0f} msg/s; ≈ {store_tb_year:,.0f} TB/year; ≈ {servers:,.0f} chat servers for connections.']},
            {'title': 'API and data model', 'prompt': 'Protocols and tables.',
             'bullets': ['HTTP for login/sign-up/profiles; WebSocket for sending and receiving messages.', 'message (message_id, chat_id, from, content, created_at); group_message keyed by (channel_id, message_id).',
                         'Per-device cur_max_message_id for sync.']},
            {'title': 'High-level design', 'prompt': 'Components and the message path.',
             'bullets': ['Stateless services (auth, profiles, groups, service discovery) behind a load balancer.', 'Stateful chat servers; presence servers; push notification service.',
                         'Key-value message store; sync queues per recipient.'], 'diagram': 'one-to-one'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'What is tricky?',
             'bullets': ['Service discovery picks a chat server by region and load.', 'Ordering: per-chat ids.', 'Multi-device sync by max id; presence via heartbeats and pub/sub.',
                         'Failures: reconnect and resync; later: end-to-end encryption, media via object storage + CDN.'], 'diagram': 'sync'},
        ],
    },
    'diagrams': [d_msg, d_sync, d_presence],
}

write_catalog()
save_chapter(chapter)
