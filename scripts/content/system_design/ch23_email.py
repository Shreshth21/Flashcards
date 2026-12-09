"""Chapter 23: Design a Distributed Email Service (design chapter). Volume 2."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
USERS = 1_000_000_000
SENT = 10
RECEIVED = 40
send_qps = USERS * SENT / 86_400
META_KB = 50
ATTACH_SHARE = 0.2
ATTACH_KB = 500
meta_pb_year = USERS * RECEIVED * 365 * META_KB / 1e12
attach_pb_year = USERS * RECEIVED * 365 * ATTACH_SHARE * ATTACH_KB / 1e12

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: sending
N1 = [node('ana', 'Ana (web)', L, 40, 'client'), node('web', 'Web servers', R, 40),
      node('q', 'Outgoing queue', R, 150, w=124), node('meta', 'Metadata DB', L, 150, 'db', w=124),
      node('smtp', 'SMTP outgoing', R, 260, w=124), node('gmail', 'Recipient server', L, 260, 'client', w=136)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'ana', 'web'), H(2, 'web', 'meta'), H(3, 'web', 'q'), H(4, 'smtp', 'q'), H(5, 'smtp', 'gmail')],
          'send an email',
          'Ana sends a message to ben@other.example from the web app. Browsers speak HTTPS to us; mail servers speak SMTP to each other.',
          ['The web app sends the email over HTTPS.',
           'The web servers check limits and size, and save it in Ana\'s Sent folder (attachments go to object storage).',
           'The email is put on the outgoing queue, so the user doesn\'t wait for the other server.',
           'SMTP workers take it, check it for spam and viruses, and look up ben\'s domain\'s mail server (MX record).',
           'They deliver it over SMTP. If the other side is down, the message stays queued and is retried with backoff.'])
d_send = diagram('send', 'Sending an email', 'Ana → ben@other.example', S1)

# ---------------------------------------------------------------- diagram 2: receiving
N2 = [node('other', 'Sender\'s server', L, 40, 'client', w=136), node('smtp', 'SMTP incoming', R, 40, w=124),
      node('q', 'Incoming queue', R, 150, w=124), node('proc', 'Mail processing', L, 150, w=124),
      node('meta', 'Metadata DB', L, 260, 'db', w=124), node('rt', 'Real-time servers', R, 260, w=136)]
S2 = Steps()
play_flow(S2, N2, [H(1, 'other', 'smtp'), H(2, 'smtp', 'q'), H(3, 'proc', 'q'), H(4, 'proc', 'meta'), H(5, 'proc', 'rt')],
          'receive an email',
          'An email arrives for Ana from another provider.',
          ['The sender\'s server connects over SMTP. The incoming server checks the sending IP, SPF, DKIM and DMARC, and accepts or rejects.',
           'Accepted mail goes on the incoming queue, which absorbs spikes.',
           'Mail processing takes it: spam and virus filters, then rules (labels, forwarding).',
           'It stores the message in Ana\'s inbox: metadata in a store partitioned by user_id; the body and attachments in object storage; it is indexed for search.',
           'If Ana is online, her real-time (WebSocket) server pushes the new mail at once; otherwise she sees it on her next sync.'])
d_recv = diagram('receive', 'Receiving an email', 'mail for Ana', S2)

chapter = {
    'slug': 'email-service', 'title': 'Design a Distributed Email Service', 'kind': 'design',
    'blurb': 'Gmail-scale email: SMTP between servers, queues for sending and receiving, per-user metadata storage, search and deliverability.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Send and receive email, fetch and search messages, mark them read, filter spam, and push new mail live, for a billion users.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{USERS / 1e9:.0f}B users × {SENT} sent a day ≈ {send_qps:,.0f} sends/s.',
                     f'{RECEIVED} received a day × ~{META_KB} KB metadata ≈ {meta_pb_year:,.0f} PB a year.',
                     f'{int(ATTACH_SHARE * 100)}% with ~{ATTACH_KB} KB attachments ≈ {attach_pb_year:,.0f} PB a year: object storage.']},
        {'heading': 'The core design',
         'bullets': ['Clients use HTTPS (and WebSocket for live updates); servers exchange mail over SMTP.',
                     'Outgoing and incoming queues decouple users from slow or failing remote servers.',
                     'Metadata in a store partitioned by user_id (Bigtable or Cassandra-like); bodies and attachments in object storage; a search index.']},
        {'heading': 'Key decisions',
         'bullets': ['Partition by user: almost every query is "this user\'s folder", so one partition answers it.',
                     'Search is per user: a custom index per mailbox, or Elasticsearch partitioned by user.',
                     'Deliverability: dedicated IPs warmed up slowly; SPF, DKIM and DMARC; feedback loops for spam complaints.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Threads (conversations) by Message-ID / In-Reply-To headers.', 'Read/unread as cheap separate updates.',
                     'Region replication for availability; legal retention.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Email service: which protocols are involved, and between whom?',
         'a': 'SMTP between mail servers (sending and receiving). Browsers and apps talk to our servers over HTTPS, plus WebSocket for live updates. IMAP/POP are for old-style desktop clients.'},
        {'id': 'c02', 'q': 'Walk through sending an email.',
         'a': 'Web servers validate it and save it in Sent → outgoing queue → SMTP workers check spam and viruses, look up the recipient\'s MX record, deliver over SMTP, and retry if the other side is down.', 'diagram': 'send'},
        {'id': 'c03', 'q': 'Walk through receiving an email.',
         'a': 'SMTP incoming checks sender authentication (SPF, DKIM, DMARC) → incoming queue → processing (spam, virus, rules) → store metadata, body and attachments, index for search → push to the user if online.', 'diagram': 'receive'},
        {'id': 'c04', 'q': 'Why queues on both the sending and receiving side?',
         'a': 'Remote servers are slow, down or rate-limit us; spam waves arrive in spikes. Queues let users get an instant answer and let workers retry and absorb bursts.'},
        {'id': 'c05', 'q': 'How do you store email metadata?',
         'a': 'Partitioned by user_id (and folder), sorted by time, in a wide-column store. Most reads are "list this user\'s folder", which hits one partition. Bodies and attachments go to object storage.'},
        {'id': 'c06', 'q': 'How do you make email search fast?',
         'a': 'Search is always within one mailbox, so index per user: a per-user inverted index, or a search cluster partitioned by user. Index on arrival, asynchronously.'},
        {'id': 'c07', 'q': 'How do you keep your outgoing mail out of other providers\' spam folders?',
         'a': 'Publish SPF, sign with DKIM, set DMARC; send from dedicated IPs warmed up gradually; stop spammers on your own platform; watch bounce and complaint rates.'},
    ],
    'design': {
        'prompt': 'Design a large-scale email service like Gmail.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Which features?',
             'bullets': ['Send, receive, fetch, search, read/unread, folders, spam filtering, live updates.', f'≈ {send_qps:,.0f} sends/s; petabytes a year of metadata and attachments.']},
            {'title': 'API and data model', 'prompt': 'What is stored?',
             'bullets': ['POST /messages, GET /folders/{id}/messages, GET /messages/{id}, GET /search?q=.',
                         'Message metadata keyed by (user_id, folder, time); bodies and attachments in object storage; per-user search index.']},
            {'title': 'High-level design', 'prompt': 'Sketch sending and receiving.',
             'bullets': ['Web servers + real-time servers; outgoing queue → SMTP out; SMTP in → incoming queue → processing → storage.'], 'diagram': 'send'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Metadata storage partitioned by user.', 'Search per mailbox.', 'Deliverability and spam.', 'Replication across regions.'], 'diagram': 'receive'},
        ],
    },
    'diagrams': [d_send, d_recv],
}

write_catalog()
save_chapter(chapter)
