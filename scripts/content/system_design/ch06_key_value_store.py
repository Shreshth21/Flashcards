"""Chapter 6: Design a Key-Value Store (design chapter)."""
import hashlib
from sdlib import Steps, H, diagram, mp, node, play_flow, text, tree, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
KEYS = 2_000_000_000
VALUE_KB = 1
REPL = 3
QPS = 120_000
raw_tb = KEYS * VALUE_KB * 1e3 / 1e12
total_tb = raw_tb * REPL
per_node_tb = 2
nodes_needed = -(-total_tb // per_node_tb)

# ---------------------------------------------------------------- diagram 1: quorum write (N=3, W=2)
NODES = [node('client', 'Client', 170, 44, 'client'), node('coord', 'Coordinator', 170, 164),
         node('n1', 'Replica A', 58, 300, 'db', w=92), node('n2', 'Replica B', 170, 300, 'db', w=92), node('n3', 'Replica C', 282, 300, 'db', w=92)]
S1 = Steps()
play_flow(S1, NODES, [
    H(1, 'client', 'coord'), H(2, 'coord', 'n1'), H(3, 'coord', 'n2'), H(4, 'coord', 'n3'),
    H(5, 'n1', 'n1', note='ack'), H(6, 'n2', 'n2', note='ack'), H(7, 'coord', 'client', reply=True),
], 'quorum write, N = 3, W = 2',
    'put(cart:42, …). The key hashes onto the ring; its 3 replicas (N = 3) are the next 3 distinct servers clockwise. Any node can act as coordinator.',
    ['The client sends put(cart:42, value) to a coordinator node.',
     'The coordinator sends the write to replica A…',
     '…to replica B…',
     '…and to replica C, all in parallel.',
     'Replica A stores it and acknowledges.',
     'Replica B acknowledges too. Two acks reach W = 2, so the write counts as successful; replica C can finish later.',
     'The coordinator tells the client the write succeeded.'],
    extras={6: ([text('rule', 'W + R > N  →  2 + 2 > 3: every read overlaps the latest write')], {})})
d_quorum = diagram('quorum', 'Quorum write', 'N = 3, W = 2, R = 2', S1)

# ---------------------------------------------------------------- diagram 2: vector clocks
S2 = Steps()
fmt = lambda vc: ', '.join(f'{k}:{v}' for k, v in sorted(vc.items()))
S2.add('Each value carries a vector clock: a counter per server that has written it. Comparing clocks tells whether one version descends from another.',
       text('clock', 'version = value + {server: counter}'))
hist = [('D1', 'written on Sx', {'Sx': 1}), ('D2', 'updated on Sx', {'Sx': 2})]
rows = []
for name, how, vc in hist:
    rows.append((name, fmt(vc)))
    S2.add(f'{name} {how}: clock [{fmt(vc)}].', mp('versions', rows, {name: 'active'}))
rows.append(('D3', fmt({'Sx': 2, 'Sy': 1})))
S2.add('Client 1 updates D2 through Sy → D3 [Sx:2, Sy:1].', mp('versions', rows, {'D3': 'active'}))
rows.append(('D4', fmt({'Sx': 2, 'Sz': 1})))
S2.add('Meanwhile client 2 also updates D2, through Sz → D4 [Sx:2, Sz:1].', mp('versions', rows, {'D4': 'active'}))
S2.add('Neither clock is ≥ the other in every entry, so D3 and D4 conflict. The store keeps both and returns both on read.',
       mp('versions', rows, {'D3': 'bad', 'D4': 'bad'}))
rows.append(('D5', fmt({'Sx': 3, 'Sy': 1, 'Sz': 1})))
S2.add('The client merges them (e.g. union of cart items) and writes through Sx → D5 [Sx:3, Sy:1, Sz:1], which descends from both.',
       mp('versions', rows, {'D5': 'good'}))
d_vc = diagram('vector-clocks', 'Vector clocks and conflicts', 'two concurrent writes', S2)

# ---------------------------------------------------------------- diagram 3: gossip failure detection
S3 = Steps()
hb = {'s1': 102, 's2': 88, 's3': 140, 's4': 97}
seen = {k: 0 for k in hb}
S3.add('Gossip: each node keeps a table of every member\'s heartbeat counter and last-updated time, bumps its own counter, and swaps tables with a few random peers.',
       mp('membership table on s1', [(k, f'hb {v}') for k, v in hb.items()]))
for rnd in range(1, 4):
    for k in ('s1', 's3', 's4'):
        hb[k] += 1 + rnd
    S3.add(f'Round {rnd}: s1, s3, s4 keep bumping their counters and gossip spreads the new values. s2\'s counter has not moved.',
           mp('membership table on s1', [(k, f'hb {v}') for k, v in hb.items()], {'s2': 'compare'}), round=rnd)
S3.add('s2 has not increased for longer than the timeout, and other nodes report the same, so s2 is marked down. No single node had to decide alone.',
       mp('membership table on s1', [(k, f'hb {v}' + (' · down' if k == 's2' else '')) for k, v in hb.items()], {'s2': 'bad'}))
d_gossip = diagram('gossip', 'Gossip failure detection', '4 nodes, s2 goes quiet', S3)

# ---------------------------------------------------------------- diagram 4: Merkle tree comparison
h = lambda s: hashlib.sha1(s.encode()).hexdigest()[:3]
buckets_a = ['k1..k3', 'k4..k6', 'k7..k9', 'k10..k12']
data_a = ['a', 'b', 'c', 'd']
data_b = ['a', 'b', 'X', 'd']


def merkle(data):
    leaves = [h(d) for d in data]
    mid = [h(leaves[0] + leaves[1]), h(leaves[2] + leaves[3])]
    return h(mid[0] + mid[1]), mid, leaves


def mtree(data, marks=None, label=None):
    root, mid, leaves = merkle(data)
    nodes = {'r': {'val': root, 'left': 'm0', 'right': 'm1'}, 'm0': {'val': mid[0], 'left': 'l0', 'right': 'l1'},
             'm1': {'val': mid[1], 'left': 'l2', 'right': 'l3'}}
    for i, v in enumerate(leaves):
        nodes[f'l{i}'] = {'val': v, 'left': None, 'right': None}
    return tree(nodes, 'r', marks, {f'l{i}': buckets_a[i] for i in range(4)}, label)


ra, rb = merkle(data_a)[0], merkle(data_b)[0]
S4 = Steps()
S4.add('Anti-entropy: two replicas build a Merkle tree over their key ranges. Leaves hash each bucket; parents hash their children.',
       mtree(data_a, label='replica A'), mtree(data_b, label='replica B'))
S4.add(f'Compare roots first: {ra} vs {rb}. Different, so something differs somewhere.',
       mtree(data_a, {'r': 'compare'}, 'replica A'), mtree(data_b, {'r': 'bad'}, 'replica B'))
S4.add('Left children match: skip that whole half without reading any keys. Right children differ: go down.',
       mtree(data_a, {'m0': 'good', 'm1': 'compare'}, 'replica A'), mtree(data_b, {'m0': 'good', 'm1': 'bad'}, 'replica B'))
S4.add('Only bucket k7..k9 differs. Sync just those keys. The work is proportional to the difference, not the data size.',
       mtree(data_a, {'l2': 'compare'}, 'replica A'), mtree(data_b, {'l2': 'bad'}, 'replica B'))
d_merkle = diagram('merkle', 'Merkle tree repair', '2 replicas, 4 buckets', S4)

chapter = {
    'slug': 'key-value-store', 'title': 'Design a Key-Value Store', 'kind': 'design',
    'blurb': 'A distributed put/get store that stays available through failures: partitioning, replication, quorums, conflicts and repair.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Store key → value pairs (values up to a few KB) with get(key) and put(key, value), across many machines, highly available, with tunable consistency.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{KEYS / 1e9:.0f} billion keys × ~{VALUE_KB} KB ≈ {raw_tb:.0f} TB; × {REPL} replicas ≈ {total_tb:.0f} TB.',
                     f'At ~{per_node_tb} TB per node, that is ≥ {nodes_needed:.0f} nodes before headroom; ~{QPS:,} requests/s spread across them.']},
        {'heading': 'Core techniques',
         'bullets': ['Partition with consistent hashing (virtual nodes for balance).', 'Replicate each key to the next N distinct servers on the ring.',
                     'Quorums: a write needs W acks, a read R replies; W + R > N gives strong consistency.', 'Vector clocks detect conflicting versions; clients reconcile.',
                     'Failures: gossip detection, sloppy quorum + hinted handoff for short outages, Merkle trees to repair replicas.']},
        {'heading': 'Storage engine', 'bullets': ['Writes: commit log → in-memory table → flushed to sorted files (SSTables).', 'Reads: memory first, then Bloom filters pick which SSTables to check.']},
        {'heading': 'The big choice', 'bullets': ['CAP: during a network partition, choose consistency (reject some requests) or availability (accept, reconcile later). Dynamo-style stores choose availability.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'State the CAP theorem in one sentence, and what it really forces you to choose.',
         'a': 'A distributed system cannot guarantee consistency, availability and partition tolerance at once. Partitions happen, so the real choice is: during a partition, stay consistent (refuse some requests) or stay available (accept them and reconcile later).'},
        {'id': 'c02', 'q': 'How is data partitioned and replicated?',
         'a': 'Consistent hashing places keys and servers on a ring; a key belongs to the first server clockwise. Its replicas are the next N−1 distinct physical servers clockwise, ideally in different data centres.'},
        {'id': 'c03', 'q': 'What do N, W and R mean, and when are reads strongly consistent?',
         'a': 'N = replicas per key, W = acks needed for a write, R = replies needed for a read. If W + R > N, every read set overlaps the latest write set, so reads see the latest value.',
         'bullets': ['W = 1 or R = 1 favours speed; W = R = 2 with N = 3 is a common balance.'], 'diagram': 'quorum'},
        {'id': 'c04', 'q': 'What is eventual consistency?',
         'a': 'If no new writes happen, all replicas converge to the same value given enough time. Reads may briefly see older data; conflicts are resolved later.'},
        {'id': 'c05', 'q': 'How do vector clocks detect a conflict?',
         'a': 'Each version carries [server: counter] pairs. If every counter in X is ≤ the matching counter in Y, Y descends from X. If neither dominates, the versions are siblings: a conflict the client must merge.',
         'bullets': ['Downsides: clients do the merging, and clocks grow (trim old entries).'], 'diagram': 'vector-clocks'},
        {'id': 'c06', 'q': 'How does a node learn that another node is down?',
         'a': 'Gossip: nodes swap membership tables of heartbeat counters with random peers. If a member\'s heartbeat stops increasing for a while, it is marked down. No all-to-all pinging needed.', 'diagram': 'gossip'},
        {'id': 'c07', 'q': 'What are sloppy quorum and hinted handoff?',
         'a': 'During a temporary failure, writes go to the first W healthy servers on the ring instead of insisting on the exact replicas. A stand-in keeps a hint and hands the data back when the original server recovers.'},
        {'id': 'c08', 'q': 'How do replicas find and fix differences after a long outage?',
         'a': 'Anti-entropy with Merkle trees: compare tree hashes top-down and only descend into branches that differ, then sync just those key ranges.', 'diagram': 'merkle'},
        {'id': 'c09', 'q': 'Describe the write path of a typical node.',
         'a': 'Append to a commit log on disk (durability) → write to an in-memory table → when it fills, flush it as an immutable sorted file (SSTable). Background compaction merges SSTables.'},
        {'id': 'c10', 'q': 'Describe the read path, and why Bloom filters matter.',
         'a': 'Check the in-memory table; if absent, use each SSTable\'s Bloom filter to skip files that certainly do not hold the key, then read the matching one(s).'},
        {'id': 'c11', 'q': 'How do you survive a whole data centre going down?',
         'a': 'Place replicas across data centres, so a key\'s N copies are never all in one place, and route requests to the surviving sites.'},
    ],
    'design': {
        'prompt': 'Design a distributed key-value store (like Dynamo or Cassandra).',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What does it need, and how big?',
             'bullets': ['get(key), put(key, value); small values (< 10 KB).', 'Highly available and partition tolerant; scales by adding nodes; low latency; tunable consistency.',
                         f'{KEYS / 1e9:.0f}B keys ≈ {raw_tb:.0f} TB raw, {total_tb:.0f} TB with {REPL} copies; ~{QPS:,} req/s.']},
            {'title': 'API and data model', 'prompt': 'What does the interface look like?',
             'bullets': ['get(key) → value(s) + context (vector clock).', 'put(key, value, context) → ok.', 'Keys hashed onto the ring; each node owns ranges (virtual nodes).']},
            {'title': 'High-level design', 'prompt': 'How do requests flow?',
             'bullets': ['Clients reach any node; it acts as coordinator for the key.', 'Coordinator forwards to N replicas, waits for W (write) or R (read) responses.',
                         'Every node is equal: no single point of failure.'], 'diagram': 'quorum'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Consistency, failures, storage.',
             'bullets': ['Choose N/W/R per use case; AP by default.', 'Vector clocks + client merge for conflicts (or last-write-wins, which loses data).',
                         'Gossip for membership; sloppy quorum + hinted handoff; Merkle-tree anti-entropy.', 'LSM storage: commit log, memtable, SSTables, Bloom filters, compaction.'],
             'diagram': 'merkle'},
        ],
    },
    'diagrams': [d_quorum, d_vc, d_gossip, d_merkle],
}

write_catalog()
save_chapter(chapter)
