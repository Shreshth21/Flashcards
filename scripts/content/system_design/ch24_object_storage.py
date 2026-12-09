"""Chapter 24: Design S3-like Object Storage (design chapter). Volume 2."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing and durability (our own assumptions)
DATA_PB = 100
REPL = 3
EC_K, EC_M = 8, 4
repl_pb = DATA_PB * REPL
ec_pb = DATA_PB * (EC_K + EC_M) / EC_K
NODE_FAIL = 0.0081     # annual failure rate of a disk


def lose_all(n, p):
    return p ** n


rep_loss = lose_all(3, NODE_FAIL)

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: upload an object
N1 = [node('client', 'Client', L, 40, 'client'), node('api', 'API service', R, 40),
      node('iam', 'IAM', L, 150), node('data', 'Data store', R, 150), node('meta', 'Metadata store', L, 260, 'db', w=124)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'client', 'api'), H(2, 'api', 'iam'), H(3, 'api', 'data'), H(4, 'data', 'api', reply=True), H(5, 'api', 'meta'),
                   H(6, 'api', 'client', reply=True)],
          'upload an object',
          'PUT /photos/2026/goa.jpg into bucket "ana-photos". Data and metadata are stored separately: data is immutable bytes; metadata is a small, searchable record.',
          ['The client sends PUT with the bytes.',
           'IAM checks Ana may write to this bucket.',
           'The API service streams the bytes to the data store, which writes them to several data nodes (replicas or erasure-coded fragments).',
           'The data store answers with a new object ID (a UUID). Nothing points at it yet.',
           'Only now is the name linked to the data: metadata row (bucket, name, version) → object ID.',
           '200 OK. A reader either sees the old version or the complete new one, never half a file.'],
          extras={4: ([text('object id', '0d9f…c41a')], {}), 5: ([mp('object metadata', [('bucket', 'ana-photos'), ('name', 'photos/2026/goa.jpg'), ('object_id', '0d9f…c41a')])], {})})
d_put = diagram('upload', 'Uploading an object', 'goa.jpg', S1)

# ---------------------------------------------------------------- diagram 2: inside the data store, and erasure coding
S2 = Steps()
S2.add('Billions of small objects as separate files would waste disk blocks and overwhelm file-system metadata. So small objects are appended into large files (like a write-ahead log).',
       arr(['obj A', 'obj B', 'goa.jpg', '…'], {2: 'active'}, label='data file /data/f-1203 (append only)', indices=False))
S2.add('A small local table records where each object lives inside those files.',
       mp('object lookup (per node)', [('0d9f…c41a', 'file f-1203, offset 52 MB, size 3.1 MB')], {'0d9f…c41a': 'active'}))
S2.add(f'Durability option 1: 3 full copies in different racks or zones. Simple and fast to read, but {REPL}× the storage ({repl_pb} PB for {DATA_PB} PB of data).',
       arr(['copy 1', 'copy 2', 'copy 3'], label='replication', indices=False), text('losing all 3 disks in a year', f'≈ {rep_loss:.1e}'))
S2.add(f'Option 2: erasure coding {EC_K}+{EC_M}. Split into {EC_K} data chunks, compute {EC_M} parity chunks; any {EC_K} of the {EC_K + EC_M} rebuild the object. Survives {EC_M} lost nodes at {(EC_K + EC_M) / EC_K:.1f}× storage ({ec_pb:.0f} PB).',
       arr([f'd{i}' for i in range(1, EC_K + 1)] + [f'p{i}' for i in range(1, EC_M + 1)], {**{i: 'done' for i in range(EC_K)}, **{EC_K + i: 'compare' for i in range(EC_M)}}, label='erasure-coded fragments', indices=False))
S2.add('The cost of erasure coding: a read touches several nodes, and repairing a lost node means reading many fragments. Hot data often stays replicated; cold data is erasure-coded.',
       mp('replication vs erasure coding', [('storage', f'{REPL}× vs {(EC_K + EC_M) / EC_K:.1f}×'), ('read', '1 node vs several'), ('repair', 'copy vs compute')]))
d_store = diagram('data-store', 'Inside the data store', 'small files, copies and parity', S2)

chapter = {
    'slug': 'object-storage', 'title': 'Design S3-like Object Storage', 'kind': 'design',
    'blurb': 'Buckets and immutable objects: separate metadata from data, pack small objects into big files, and choose replication or erasure coding.',
    'readMinutes': 5,
    'recap': [
        {'heading': 'The problem', 'body': ['Store and retrieve objects (any bytes, from bytes to terabytes) in buckets by name, with very high durability, versioning and big uploads. Objects are never edited in place, only replaced.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DATA_PB} PB of data: {REPL} copies need {repl_pb} PB; erasure coding {EC_K}+{EC_M} needs ≈ {ec_pb:.0f} PB.',
                     'Durability target: 11 nines (99.999999999%).']},
        {'heading': 'The core design',
         'bullets': ['API service (stateless) + IAM; a metadata store (bucket, name, version → object ID); a data store of data nodes.',
                     'The data store: a placement service knows the cluster layout; data is spread across nodes, racks and zones.',
                     'Small objects are appended into large files; a per-node table maps object ID → (file, offset, size).']},
        {'heading': 'Key decisions',
         'bullets': ['Separate metadata (small, mutable, queried) from data (large, immutable).', 'Replication vs erasure coding: speed and simplicity vs storage cost.',
                     'Write data first, then metadata: a crash leaves an orphan to garbage-collect, never a dangling name.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Multipart upload for large files: parts in parallel, then complete.', 'Versioning: new versions get new IDs; delete adds a marker.',
                     'Garbage collection and compaction of deleted objects inside data files.', 'Checksums on every chunk to catch corruption.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Object storage: why separate metadata from object data?',
         'a': 'Metadata is small, mutable and queried (list a bucket by prefix); data is large and immutable. They scale and are stored completely differently.', 'diagram': 'upload'},
        {'id': 'c02', 'q': 'Walk through uploading an object.',
         'a': 'API service → IAM check → write bytes to the data store, which returns a new object ID → write metadata (bucket, name) → object ID → respond.', 'diagram': 'upload'},
        {'id': 'c03', 'q': 'Why store many small objects inside one large file?',
         'a': 'One file per object wastes disk blocks and overwhelms the file system\'s inode and metadata limits. Appending objects into big files, with a lookup table of offsets, avoids both.', 'diagram': 'data-store'},
        {'id': 'c04', 'q': 'Replication vs erasure coding?',
         'a': f'Replication: {REPL} full copies, simple, fast reads, {REPL}× storage. Erasure coding {EC_K}+{EC_M}: survives {EC_M} lost nodes at {(EC_K + EC_M) / EC_K:.1f}× storage, but reads and repairs touch many nodes.', 'diagram': 'data-store'},
        {'id': 'c05', 'q': 'How does a large (5 GB) upload work?',
         'a': 'Multipart upload: start the upload, send parts in parallel (each retried alone if it fails), then complete it, which stitches the parts together. Abandoned parts are cleaned up later.'},
        {'id': 'c06', 'q': 'How does versioning work?',
         'a': 'Each PUT to the same name creates a new version with its own object ID; reads return the latest. Delete adds a delete marker instead of erasing older versions.'},
        {'id': 'c07', 'q': 'How do you detect silently corrupted data?',
         'a': 'Store a checksum (MD5, CRC) with each object or chunk and verify it on read and in background scrubbing; repair from another copy or the parity fragments.'},
        {'id': 'c08', 'q': 'Why write data before metadata?',
         'a': 'If the server crashes between the two, you get unreferenced data (garbage collected later) rather than a name pointing at missing bytes.'},
    ],
    'design': {
        'prompt': 'Design an object storage service like Amazon S3.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What operations and guarantees?',
             'bullets': ['Buckets; PUT/GET/DELETE objects; list by prefix; versioning; large uploads.', 'Eleven nines of durability, high availability, storage efficiency.']},
            {'title': 'API and data model', 'prompt': 'What is stored where?',
             'bullets': ['PUT/GET/DELETE /{bucket}/{key}; GET /{bucket}?prefix=; multipart endpoints.',
                         'Metadata: bucket table; object table (bucket, name, version → object_id). Data: files of packed objects + lookup tables on nodes.']},
            {'title': 'High-level design', 'prompt': 'Sketch the components.',
             'bullets': ['Load balancer → API service + IAM; metadata store; data store with placement service, data routing and data nodes.'], 'diagram': 'upload'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Packing small objects; lookup tables.', 'Replication vs erasure coding; failure domains.', 'Checksums; garbage collection.', 'Scaling metadata (shard by bucket + name).'],
             'diagram': 'data-store'},
        ],
    },
    'diagrams': [d_put, d_store],
}

write_catalog()
save_chapter(chapter)
