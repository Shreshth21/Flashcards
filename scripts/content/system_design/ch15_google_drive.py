"""Chapter 15: Design Google Drive (design chapter)."""
import hashlib
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
USERS = 40_000_000
DAU = 8_000_000
FREE_GB = 15
UPLOADS = 2
FILE_KB = 600
alloc_pb = USERS * FREE_GB / 1e6
up_qps = DAU * UPLOADS / 86_400
daily_tb = DAU * UPLOADS * FILE_KB / 1e9

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: upload on one device, sync to another
N1 = [node('lap', 'Ana\'s laptop', L, 40, 'client'), node('api', 'API servers', R, 40), node('block', 'Block servers', L, 150),
      node('meta', 'Metadata DB', R, 150, 'db'), node('store', 'Cloud storage', L, 260, 'db'), node('notif', 'Notification service', R, 260, w=136),
      node('phone', 'Ana\'s phone', R, 370, 'client')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'lap', 'api'), H(2, 'api', 'meta'), H(3, 'lap', 'block'), H(4, 'block', 'store'), H(5, 'block', 'meta'), H(6, 'meta', 'notif'),
    H(7, 'notif', 'phone'), H(8, 'phone', 'phone', note='download'),
], 'upload and sync',
    'Ana saves report.pdf on her laptop. Metadata and file content take separate paths; her phone should show the new file within seconds.',
    ['The desktop client tells the API servers about the new file (name, size, folder).',
     'The file\'s metadata row is added with status "uploading".',
     'The client sends the file to the block servers.',
     'Block servers split it into ~4 MB blocks, compress and encrypt each, and store them in cloud storage (S3-like), keyed by block hash.',
     'They record the block list for this file version and set the status to "uploaded".',
     'The change is published to the notification service.',
     'Ana\'s phone holds a long-polling connection; it is told that report.pdf changed.',
     'The phone asks for the new metadata and downloads only the blocks it does not already have.'])
d_sync = diagram('sync', 'Upload and sync', 'report.pdf, laptop → phone', S1)

# ---------------------------------------------------------------- diagram 2: delta sync and dedupe with blocks
h = lambda s: hashlib.sha1(s.encode()).hexdigest()[:5]
v1 = ['intro', 'data', 'charts', 'notes']
v2 = ['intro', 'data', 'charts v2', 'notes']
S2 = Steps()
S2.add('The file is split into fixed-size blocks; each block is named by the hash of its content.',
       arr([h(b) for b in v1], label='version 1 blocks', indices=False), mp('cloud storage', [(h(b), 'stored') for b in v1]))
S2.add('Ana edits the charts section. Only the third block\'s content changes, so only its hash changes.',
       arr([h(b) for b in v2], {2: 'active'}, label='version 2 blocks', indices=False), text('changed', f'{h(v1[2])} → {h(v2[2])}'))
S2.add('Delta sync: upload just the changed block. The other three are already stored and are simply referenced again.',
       arr([h(b) for b in v2], {0: 'done', 1: 'done', 2: 'good', 3: 'done'}, label='version 2 blocks', indices=False),
       mp('cloud storage', [(h(b), 'stored') for b in v1] + [(h(v2[2]), 'new')], {h(v2[2]): 'good'}), uploaded='1 of 4 blocks')
S2.add('Dedupe: if another file (or user) has a block with the same hash, it is stored once. Versions are just lists of block hashes.',
       mp('file versions', [('report.pdf v1', ' '.join(h(b) for b in v1)), ('report.pdf v2', ' '.join(h(b) for b in v2))]))
d_delta = diagram('delta', 'Blocks, delta sync and dedupe', 'report.pdf v1 → v2', S2)

# ---------------------------------------------------------------- diagram 3: conflict
S3 = Steps()
S3.add('Ana and Ben both edit plan.docx (version 7) while offline.', mp('plan.docx', [('server', 'v7'), ('Ana', 'editing v7'), ('Ben', 'editing v7')]))
S3.add('Ana syncs first: her change is accepted as version 8.', mp('plan.docx', [('server', 'v8 (Ana)'), ('Ana', 'v8 ✓'), ('Ben', 'editing v7')], {'Ana': 'good'}))
S3.add('Ben syncs: his edit is based on v7, but the server is at v8. Conflict.', mp('plan.docx', [('server', 'v8 (Ana)'), ('Ana', 'v8 ✓'), ('Ben', 'based on v7')], {'Ben': 'bad'}))
S3.add('First write wins. Ben keeps both: the server\'s v8 and his own copy ("plan (Ben\'s conflicted copy).docx") to merge or discard.',
       mp('plan.docx', [('server', 'v8 (Ana)'), ('Ben', 'v8 + conflicted copy')], {'Ben': 'compare'}))
d_conflict = diagram('conflict', 'Sync conflicts', 'two offline edits', S3)

chapter = {
    'slug': 'google-drive', 'title': 'Design Google Drive', 'kind': 'design',
    'blurb': 'File storage and sync across devices: block servers, delta sync, metadata consistency, notifications, and conflicts.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Users upload, download and share files, and see changes synced across their devices, with revision history and no data loss.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{USERS // 1_000_000}M users × {FREE_GB} GB free ≈ {alloc_pb:,.0f} PB allocated (most of it unused).',
                     f'{DAU // 1_000_000}M daily users × {UPLOADS} uploads ≈ {up_qps:,.0f} uploads/s; ~{FILE_KB} KB each ≈ {daily_tb:,.1f} TB new a day.']},
        {'heading': 'The core design',
         'bullets': ['Block servers split files into blocks, compress, encrypt, and store them in cloud storage.', 'Metadata (users, files, versions, block lists) in a strongly consistent relational DB with a cache.',
                     'API servers for metadata; a notification service (long polling) tells clients about changes; an offline backup queue for clients that are away.']},
        {'heading': 'Key ideas', 'bullets': ['Delta sync: only changed blocks travel.', 'Dedupe blocks by hash.', 'First write wins; the loser gets a conflicted copy.', 'Cold data to cheaper storage tiers; cap stored versions.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Why split files into blocks?',
         'a': 'Only changed blocks need uploading (delta sync), identical blocks are stored once (dedupe), uploads can resume and run in parallel, and big files are handled in manageable pieces.', 'diagram': 'delta'},
        {'id': 'c02', 'q': 'What do block servers do?',
         'a': 'Split uploads into blocks (~4 MB), compress and encrypt each, upload them to cloud storage, and record which blocks make up each file version.', 'diagram': 'sync'},
        {'id': 'c03', 'q': 'Why does metadata need strong consistency here?',
         'a': 'All devices must agree on which version of a file is current. Showing different versions on different devices looks like data loss. A relational database with ACID transactions fits; caches must be invalidated on writes.'},
        {'id': 'c04', 'q': 'How do other devices learn about a change?',
         'a': 'A notification service. Clients hold long-polling connections; when a file changes, waiting clients are told and fetch the new metadata and blocks. (Long polling is enough: updates are infrequent and one-way.)', 'diagram': 'sync'},
        {'id': 'c05', 'q': 'What is delta sync?',
         'a': 'When a file changes, only the modified blocks are uploaded (and downloaded by other devices), not the whole file.', 'diagram': 'delta'},
        {'id': 'c06', 'q': 'How are sync conflicts resolved?',
         'a': 'The first version to reach the server wins. The later one is kept as a conflicted copy so the user can merge or discard it.', 'diagram': 'conflict'},
        {'id': 'c07', 'q': 'Upload: why do metadata and file content go in parallel?',
         'a': 'The client registers the file (status "uploading") through the API while the content streams to block servers; when the blocks are stored, the status flips to "uploaded" and other devices are notified.', 'diagram': 'sync'},
        {'id': 'c08', 'q': 'How do you keep storage costs down?',
         'a': 'Dedupe blocks, limit the number of versions kept (favour recent ones), and move cold data to cheaper archive storage.'},
        {'id': 'c09', 'q': 'What happens when a device is offline during changes?',
         'a': 'Its notifications wait in an offline backup queue; when it reconnects it pulls all changes since its last sync.'},
        {'id': 'c10', 'q': 'What fails, and how do you recover?',
         'a': 'Block or API server: others take over behind the load balancer. Cloud storage: replicated across regions. Metadata DB: replicated, with failover to a replica. Notification server: clients reconnect to another.'},
    ],
    'design': {
        'prompt': 'Design a file storage and sync service like Google Drive or Dropbox.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Features and numbers.',
             'bullets': ['Upload/download, sync across devices, revision history, sharing, notifications; files up to 10 GB; encrypted.', 'Reliability (no data loss) above all; fast sync; low bandwidth use.',
                         f'{USERS // 1_000_000}M users, {DAU // 1_000_000}M daily; ≈ {up_qps:,.0f} uploads/s; ≈ {alloc_pb:,.0f} PB allocated.']},
            {'title': 'API and data model', 'prompt': 'Endpoints and tables.',
             'bullets': ['POST /files/upload (simple or resumable), GET /files/download?path=, GET /files/list_revisions?path=.', 'user, device, namespace (root folder), file, file_version, block (hash, order) in a relational DB.']},
            {'title': 'High-level design', 'prompt': 'Components and the sync path.',
             'bullets': ['Clients → load balancer → API servers (metadata) and block servers (content) → cloud storage.', 'Metadata DB + cache; notification service (long polling); offline backup queue; cold storage.'], 'diagram': 'sync'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Sync efficiency and correctness.',
             'bullets': ['Blocks: delta sync, compression, encryption, dedupe by hash.', 'Strong consistency for metadata; cache invalidation.', 'First write wins + conflicted copies.',
                         'Failure handling for every component; version limits and cold storage for cost.'], 'diagram': 'delta'},
        ],
    },
    'diagrams': [d_sync, d_delta, d_conflict],
}

write_catalog()
save_chapter(chapter)
