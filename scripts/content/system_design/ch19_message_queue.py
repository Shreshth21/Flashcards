"""Chapter 19: Design a Distributed Message Queue (design chapter). Volume 2."""
import zlib
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
MSG_KB = 1
IN_MB_S = 100          # incoming
RETAIN_DAYS = 14
REPLICAS = 3
msgs_s = IN_MB_S * 1000 / MSG_KB
store_tb = IN_MB_S * 86_400 * RETAIN_DAYS * REPLICAS / 1e6

PARTS = 3


def part(key):
    return zlib.crc32(key.encode()) % PARTS


KEYS = ['order-17', 'order-42', 'order-99']
P = {k: part(k) for k in KEYS}

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: produce with replication
N1 = [node('prod', 'Producer', L, 40, 'client'), node('lead', 'Broker 1 (leader)', R, 40, w=136),
      node('f1', 'Broker 2 (follower)', R, 150, w=136), node('f2', 'Broker 3 (follower)', L, 150, w=136)]
S1 = Steps()
k = 'order-42'
play_flow(S1, N1, [H(1, 'prod', 'prod', note='key → partition'), H(2, 'prod', 'lead'), H(3, 'f1', 'lead'), H(4, 'f2', 'lead'), H(5, 'lead', 'prod', reply=True)],
          'produce, acks=all',
          f'Topic "orders" has {PARTS} partitions, each replicated on 3 brokers. Only the partition\'s leader takes writes.',
          [f'The producer hashes the key "{k}" to partition {P[k]}, so every event for this order lands in the same partition, in order.',
           f'It sends a batch to the leader of partition {P[k]}, which appends it to the end of its log.',
           'Follower on broker 2 pulls the new messages and appends them.',
           'Follower on broker 3 does the same. Both are now in sync (in the ISR, the in-sync replica set).',
           'With acks=all the leader answers only now, so an acknowledged message survives losing the leader.'],
          extras={1: ([mp('hash(key) % 3', [(kk, f'partition {v}') for kk, v in P.items()], {k: 'active'})], {}),
                  2: ([arr(['m0', 'm1', 'm2', 'm3', 'm4 (new)'], {4: 'active'}, label=f'partition {P[k]} log (leader)')], {})})
d_produce = diagram('produce', 'Producing a message', f'key {k}, acks=all', S1)

# ---------------------------------------------------------------- diagram 2: consumer groups and offsets
S2 = Steps()
log = ['m0', 'm1', 'm2', 'm3', 'm4', 'm5']
S2.add('A partition is an append-only log. Messages are not deleted when read; each consumer group just remembers how far it got (its offset).',
       arr(log, label='partition 0', pointers={'billing': 2, 'analytics': 5}))
S2.add('Group "billing" reads from its offset, processes m2 and m3, then commits offset 4.',
       arr(log, {2: 'done', 3: 'done'}, label='partition 0', pointers={'billing': 4, 'analytics': 5}), mp('committed offsets', [('billing / p0', 4), ('analytics / p0', 5)], {'billing / p0': 'good'}))
S2.add('Within a group, each partition is read by exactly one consumer, so order is kept per partition. More partitions = more consumers in parallel.',
       mp('group billing', [('consumer A', 'partitions 0, 1'), ('consumer B', 'partition 2')]))
S2.add('Consumer B crashes. A rebalance hands partition 2 to consumer A, which resumes from B\'s last committed offset.',
       mp('group billing (after rebalance)', [('consumer A', 'partitions 0, 1, 2'), ('consumer B', '(gone)')], {'consumer B': 'bad'}))
S2.add('Commit after processing → at-least-once (a crash replays a few messages). Commit before → at-most-once (a crash skips them).',
       mp('delivery', [('at-most-once', 'commit, then process'), ('at-least-once', 'process, then commit'), ('exactly-once', 'at-least-once + idempotent writes')]))
d_consume = diagram('consume', 'Consumer groups and offsets', 'group billing', S2)

chapter = {
    'slug': 'message-queue', 'title': 'Design a Distributed Message Queue', 'kind': 'design',
    'blurb': 'A Kafka-like log: topics split into partitions, replicated across brokers, read by consumer groups at their own offsets.',
    'readMinutes': 5,
    'recap': [
        {'heading': 'The problem', 'body': ['Producers send messages to topics; consumers read them. Messages are kept for days so they can be replayed, order is kept within a partition, and losing a broker loses nothing acknowledged.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{IN_MB_S} MB/s in at ~{MSG_KB} KB each ≈ {msgs_s:,.0f} messages/s.',
                     f'Kept {RETAIN_DAYS} days with {REPLICAS} replicas ≈ {store_tb:,.0f} TB of disk.']},
        {'heading': 'The core design',
         'bullets': ['A topic is split into partitions; each partition is an append-only log of segment files on disk, written sequentially.',
                     'Each partition has a leader broker and followers; a coordination service (ZooKeeper or a Raft controller) tracks brokers and leaders.',
                     'Consumer groups pull from partitions and commit offsets; each partition is read by one consumer per group.']},
        {'heading': 'Key decisions',
         'bullets': ['Sequential disk writes and batching are why a log on disk can be fast.', 'acks=0 / 1 / all trades latency for durability.',
                     'Pull (consumers set their pace) rather than push.', 'Key-based partitioning keeps related messages ordered.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Retention by time or size; log compaction keeps only the latest value per key.', 'Adding partitions changes key → partition mapping.',
                     'Delayed and scheduled messages; filtering by tag.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Message queue: what is a partition, and why have several per topic?',
         'a': 'An ordered, append-only log that is a slice of the topic. Partitions spread a topic over brokers and let several consumers in a group read in parallel.', 'diagram': 'consume'},
        {'id': 'c02', 'q': 'How do you keep all events for one order in sequence?',
         'a': 'Give them the same key (the order ID). The producer hashes the key to pick the partition, and order is guaranteed within a partition.', 'diagram': 'produce'},
        {'id': 'c03', 'q': 'What do acks=0, acks=1 and acks=all mean?',
         'a': 'acks=0: don\'t wait (fastest, may lose data). acks=1: the leader wrote it (lost if the leader dies before followers copy it). acks=all: every in-sync replica has it (slowest, safest).', 'diagram': 'produce'},
        {'id': 'c04', 'q': 'What is the ISR (in-sync replica set)?',
         'a': 'The replicas that have caught up with the leader. acks=all waits for them; if the leader fails, a new leader is chosen from the ISR so no acknowledged message is lost.'},
        {'id': 'c05', 'q': 'How does a consumer group track progress, and what happens when a consumer dies?',
         'a': 'It commits an offset per partition. When a consumer dies, a rebalance gives its partitions to others, which resume from the last committed offset.', 'diagram': 'consume'},
        {'id': 'c06', 'q': 'At-most-once, at-least-once, exactly-once: how do you get each?',
         'a': 'Commit before processing: at-most-once. Commit after: at-least-once (duplicates possible). Exactly-once in practice: at-least-once plus idempotent processing (or transactions).'},
        {'id': 'c07', 'q': 'Why can a queue that writes everything to disk still be fast?',
         'a': 'It only appends, so disk writes are sequential; it batches messages; and reads of recent data come from the OS page cache.'},
        {'id': 'c08', 'q': 'Why do consumers pull rather than the broker pushing?',
         'a': 'Each consumer reads at its own pace and in batches; a slow consumer just falls behind instead of being overwhelmed. Cost: polling when idle (long polling helps).'},
    ],
    'design': {
        'prompt': 'Design a distributed message queue like Kafka.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What guarantees, and how much data?',
             'bullets': ['Produce and consume; repeated consumption; keep messages ~2 weeks; order within a partition; configurable delivery guarantees.',
                         f'≈ {msgs_s:,.0f} messages/s, ≈ {store_tb:,.0f} TB stored with replicas.']},
            {'title': 'Data model', 'prompt': 'How are messages laid out?',
             'bullets': ['Message: key, value, timestamp, offset. Topic → partitions → segment files on disk.', 'Offsets per (group, partition) stored by the queue itself.']},
            {'title': 'High-level design', 'prompt': 'Which components?',
             'bullets': ['Brokers hold partition replicas; a coordination service tracks brokers, leaders and group membership.',
                         'Producers route by key to the partition leader; consumers in groups pull and commit offsets.'], 'diagram': 'produce'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Replication, ISR and acks.', 'Rebalancing consumer groups.', 'Delivery semantics and idempotency.', 'Retention, compaction, adding partitions.'],
             'diagram': 'consume'},
        ],
    },
    'diagrams': [d_produce, d_consume],
}

write_catalog()
save_chapter(chapter)
