"""Chapter 14: Design YouTube (design chapter)."""
from sdlib import Steps, H, L_, arch, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 8_000_000
UPLOAD_SHARE = 0.05
VIDEO_MB = 250
VIEWS = 6
VIEW_MB = 150
CDN_PER_GB = 0.02
upload_tb = DAU * UPLOAD_SHARE * VIDEO_MB / 1e6
egress_tb = DAU * VIEWS * VIEW_MB / 1e6
cdn_cost = egress_tb * 1000 * CDN_PER_GB

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: uploading a video
N1 = [node('client', 'Creator', L, 40, 'client'), node('api', 'API servers', R, 40), node('orig', 'Original storage', L, 150, 'db', w=124),
      node('meta', 'Metadata DB', R, 150, 'db'), node('trans', 'Transcoders', L, 260), node('queue', 'Completion queue', R, 260, 'cache', w=124),
      node('tstore', 'Transcoded storage', L, 370, 'db', w=124), node('cdn', 'CDN', R, 370)]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'client', 'api'), H(2, 'api', 'client', reply=True), H(3, 'client', 'orig'), H(4, 'orig', 'trans'), H(5, 'trans', 'tstore'),
    H(6, 'tstore', 'cdn'), H(7, 'trans', 'queue'), H(8, 'queue', 'meta'),
], 'upload a video',
    'A creator uploads a 250 MB video. The file and its metadata travel separately; the video goes straight to blob storage, not through the API servers.',
    ['The app asks the API servers for an upload URL (and sends title, description).',
     'It gets back a pre-signed URL for blob storage, valid for a short time.',
     'The app uploads the file directly to original storage, in chunks, so a dropped connection only resends the missing chunk.',
     'Transcoders pick up the new file.',
     'They encode it into several formats and resolutions (a DAG of tasks) and save the results.',
     'Popular renditions are pushed to the CDN, close to viewers.',
     'When transcoding finishes, an event goes onto the completion queue.',
     'A completion handler marks the video ready in the metadata DB (and its cache). Viewers can now find and play it.'])
d_upload = diagram('upload', 'Uploading a video', '250 MB upload → ready to stream', S1)

# ---------------------------------------------------------------- diagram 2: transcoding DAG
# Drawn as an architecture picture (boxes and arrows) so task names stay readable on a phone.
DN = {'orig': node('orig', 'Original file', 170, 26, w=124), 'split': node('split', 'Split', 170, 112, w=96),
      'v': node('v', 'Video', 58, 200, w=92), 'meta': node('meta', 'Metadata', 170, 200, w=92), 'a': node('a', 'Audio', 282, 200, w=92),
      'e360': node('e360', '360p', 44, 292, w=70), 'e720': node('e720', '720p', 124, 292, w=70), 'thumb': node('thumb', 'Thumbs', 216, 292, w=70),
      'aac': node('aac', 'AAC', 296, 292, w=70), 'merge': node('merge', 'Merge', 170, 384, w=110)}
DE = [('orig', 'split'), ('split', 'v'), ('split', 'meta'), ('split', 'a'), ('v', 'e360'), ('v', 'e720'), ('v', 'thumb'), ('a', 'aac'),
      ('e360', 'merge'), ('e720', 'merge'), ('thumb', 'merge'), ('aac', 'merge'), ('meta', 'merge')]
stages = [['orig'], ['split'], ['v', 'meta', 'a'], ['e360', 'e720', 'thumb', 'aac'], ['merge']]
caps = ['The original file arrives.', 'The preprocessor splits it into video, audio and metadata (and into short GOP chunks so work runs in parallel).',
        'Each stream gets its own tasks. The DAG is set by the creator\'s settings: which resolutions, thumbnails, watermark…',
        'Independent tasks run in parallel on workers: encode 360p and 720p, make thumbnails, encode audio.',
        'When all inputs of "merge" are done, the outputs are assembled into the final renditions.']
dag = lambda marks: arch(list(DN.values()), [L_(a, b) for a, b in DE], marks, 'transcoding tasks')
S2 = Steps()
S2.add('Transcoding as a DAG (directed acyclic graph): each box is a task, and a line means the lower task needs the output of the upper one.', dag({}))
done = []
for st_, cap in zip(stages, caps):
    S2.add(cap, dag({**{x: 'done' for x in done}, **{x: 'active' for x in st_}}))
    done += st_
S2.add('A scheduler hands ready tasks to a resource manager, which places them on free workers. Different videos get different DAGs.',
       dag({x: 'found' for x in done}))
d_dag = diagram('dag', 'Transcoding as a DAG', 'one upload', S2)

# ---------------------------------------------------------------- diagram 3: adaptive bitrate streaming
BW = [6.0, 5.2, 1.4, 0.9, 3.1, 7.5]       # measured Mbit/s while playing
LADDER = [(0.7, '360p'), (2.5, '720p'), (5.0, '1080p')]
pick = lambda b: [n for r, n in LADDER if r <= b * 0.9][-1] if any(r <= b * 0.9 for r, _ in LADDER) else '240p'
S3 = Steps()
chosen = []
S3.add('Streaming: the video is cut into ~4-second segments, each encoded at several bitrates. The player picks one per segment based on measured bandwidth.',
       mp('renditions', [(n, f'{r} Mbit/s') for r, n in LADDER]))
for i, b in enumerate(BW):
    c = pick(b)
    chosen.append(c)
    S3.add(f'Segment {i + 1}: bandwidth ≈ {b} Mbit/s → fetch {c} (keeping ~10% headroom).',
           arr(chosen + ['·'] * (len(BW) - len(chosen)), {i: 'active'}, label='segments played', indices=False), bandwidth=f'{b} Mb/s')
S3.add('Quality drops in the tunnel and recovers after, without the video stopping to buffer. Protocols: HLS, MPEG-DASH.',
       arr(chosen, {i: ('bad' if c in ('360p', '240p') else 'good') for i, c in enumerate(chosen)}, label='segments played', indices=False))
d_abr = diagram('abr', 'Adaptive bitrate streaming', '6 segments, changing bandwidth', S3)

chapter = {
    'slug': 'youtube', 'title': 'Design YouTube', 'kind': 'design',
    'blurb': 'Upload, transcode and stream video to millions: blob storage, a transcoding DAG, CDNs, and keeping CDN costs sane.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Creators upload videos; viewers stream them smoothly on any device and network. Two flows: upload (with transcoding) and streaming.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users; {UPLOAD_SHARE:.0%} upload a ~{VIDEO_MB} MB video a day → ≈ {upload_tb:,.0f} TB of new originals daily.',
                     f'{VIEWS} views a day each at ~{VIEW_MB} MB → ≈ {egress_tb:,.0f} TB served daily; at ${CDN_PER_GB}/GB from a CDN ≈ ${cdn_cost:,.0f} a day.']},
        {'heading': 'The core design',
         'bullets': ['Metadata (title, owner, status) in a database + cache via API servers; video files in blob storage.', 'Upload: pre-signed URL → direct chunked upload → transcoding DAG → transcoded storage → CDN → completion queue updates metadata.',
                     'Stream: from the nearest CDN edge using adaptive bitrate (HLS/DASH).']},
        {'heading': 'Cost and safety', 'bullets': ['Serve popular videos from CDNs, long-tail videos from your own servers; encode rarely watched videos on demand.', 'Pre-signed URLs and DRM/encryption/watermarks protect content.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Why transcode uploaded videos at all?',
         'a': 'Raw videos are huge, devices support different formats, and networks vary. Transcoding makes several compressed versions (codecs and resolutions) so every viewer gets something that plays well.', 'diagram': 'dag'},
        {'id': 'c02', 'q': 'Why model transcoding as a DAG?',
         'a': 'Each video needs different processing steps with dependencies (split → encode → merge). A DAG lets creators customise steps and lets independent tasks run in parallel on many workers.', 'diagram': 'dag'},
        {'id': 'c03', 'q': 'Walk through the upload flow.',
         'a': 'Get a pre-signed URL from the API → upload directly to original storage (chunked) → transcoders process it → transcoded files saved and pushed to the CDN → a completion event updates the metadata so the video becomes visible.', 'diagram': 'upload'},
        {'id': 'c04', 'q': 'What is a pre-signed URL and why use one?',
         'a': 'A time-limited URL with a signature that lets the client write one object to blob storage. Only authorised users can upload, and the large file never passes through your API servers.', 'diagram': 'upload'},
        {'id': 'c05', 'q': 'Why upload in chunks (GOPs or byte ranges)?',
         'a': 'If the connection drops, only the failed chunk is resent; chunks can upload in parallel; and transcoding can start before the whole file arrives.'},
        {'id': 'c06', 'q': 'How does adaptive bitrate streaming work?',
         'a': 'Videos are split into short segments, each available at several bitrates. The player measures bandwidth and picks the best rendition for each next segment, so quality adapts instead of buffering.', 'diagram': 'abr'},
        {'id': 'c07', 'q': 'How can you cut CDN costs?',
         'a': 'Serve only popular videos (and popular regions) from the CDN; serve the long tail from your own servers; encode rarely watched videos on demand; partner with ISPs for local caches.'},
        {'id': 'c08', 'q': 'How do you make transcoding fast and robust?',
         'a': 'Parallelise tasks across workers, use message queues between stages so they scale independently, place upload centres near users, and retry failed tasks.'},
        {'id': 'c09', 'q': 'Where do metadata and video files live?',
         'a': 'Metadata (video info, users, status) in a sharded, replicated database with a cache. Video files in blob storage (originals and transcoded versions).'},
        {'id': 'c10', 'q': 'How do you protect copyrighted content?',
         'a': 'DRM systems (like FairPlay, Widevine), AES encryption of segments with key exchange at play time, and visible watermarks.'},
    ],
    'design': {
        'prompt': 'Design a video sharing platform like YouTube.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Features and numbers.',
             'bullets': ['Upload quickly; smooth streaming; change quality; mobile, web, TV; low cost; reliable.',
                         f'≈ {upload_tb:,.0f} TB of new originals a day; ≈ {egress_tb:,.0f} TB served a day (≈ ${cdn_cost:,.0f}/day on a CDN).']},
            {'title': 'API and data model', 'prompt': 'What is stored where?',
             'bullets': ['POST /videos → {upload_url}; PUT chunks to blob storage; GET /videos/{id} → metadata + manifest URL.', 'videos (id, owner, title, status, renditions), users; files in blob storage keyed by video and rendition.']},
            {'title': 'High-level design', 'prompt': 'Upload and stream paths.',
             'bullets': ['Upload: API → pre-signed URL → original storage → transcoders → transcoded storage → CDN; completion queue → metadata.', 'Stream: player fetches the manifest, then segments from the nearest CDN.'], 'diagram': 'upload'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Transcoding, speed, cost.',
             'bullets': ['DAG model: preprocessor, scheduler, resource manager, task workers, temp storage.', 'Parallelism with queues; chunked uploads; upload centres near users.',
                         'Adaptive bitrate (HLS/DASH).', 'CDN cost control; DRM and encryption; retries for failures.'], 'diagram': 'dag'},
        ],
    },
    'diagrams': [d_upload, d_dag, d_abr],
}

write_catalog()
save_chapter(chapter)
