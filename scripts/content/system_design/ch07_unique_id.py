"""Chapter 7: Design a Unique ID Generator in Distributed Systems (design chapter)."""
from datetime import datetime, timezone
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- Snowflake-style layout (our own example values)
EPOCH = datetime(2020, 1, 1, tzinfo=timezone.utc)
NOW = datetime(2026, 12, 8, 9, 30, 15, 250000, tzinfo=timezone.utc)
ts = int((NOW - EPOCH).total_seconds() * 1000)
DC, MACHINE, SEQ = 3, 17, 5
BITS = [('sign', 1), ('timestamp', 41), ('datacenter', 5), ('machine', 5), ('sequence', 12)]
uid = (ts << 22) | (DC << 17) | (MACHINE << 12) | SEQ
years = (2 ** 41) / 1000 / 3600 / 24 / 365.25
per_ms = 2 ** 12

S1 = Steps()
layout = lambda marks=None: mp('64 bits, left to right', [(n, f'{b} bit' + ('s' if b > 1 else '')) for n, b in BITS], {BITS[k][0]: v for k, v in (marks or {}).items()})
S1.add('A Snowflake-style ID packs 64 bits: a sign bit, a timestamp, where it was made, and a per-millisecond counter.', layout())
S1.add('Sign: 1 bit, always 0, so the ID stays a positive signed 64-bit integer.', layout({0: 'active'}))
S1.add(f'Timestamp: 41 bits of milliseconds since our own epoch ({EPOCH.date()}). Now = {ts:,} ms. 41 bits last about {years:.0f} years.',
       layout({1: 'active'}), text('timestamp', f'{ts:,} = {ts:b}'))
S1.add(f'Datacenter: 5 bits (32 sites). This one is {DC} = {DC:05b}.', layout({2: 'active'}))
S1.add(f'Machine: 5 bits (32 machines per site). This one is {MACHINE} = {MACHINE:05b}.', layout({3: 'active'}))
S1.add(f'Sequence: 12 bits, reset every millisecond: up to {per_ms:,} IDs per ms per machine. This is the {SEQ + 1}th ID this ms: {SEQ}.',
       layout({4: 'active'}))
S1.add(f'Shift and OR the parts together: ({ts:,} << 22) | ({DC} << 17) | ({MACHINE} << 12) | {SEQ} = {uid:,}.',
       layout({i: 'found' for i in range(5)}), text('id', f'{uid:,}'))
S1.add('IDs made a millisecond later start with a larger timestamp, so they sort roughly by time with no coordination between machines.',
       mp('next IDs from this machine', [(f'+{d} ms, seq 0', f'{((ts + d) << 22) | (DC << 17) | (MACHINE << 12):,}') for d in (1, 2)]))
d_snow = diagram('snowflake', 'Snowflake ID layout', f'{NOW:%Y-%m-%d %H:%M:%S}, dc {DC}, machine {MACHINE}', S1)

# ---------------------------------------------------------------- multi-master auto-increment
S2 = Steps()
S2.add('Multi-master: each database auto-increments by k (the number of servers). With 2 servers: one hands out odd IDs, the other even.',
       mp('IDs handed out', [('db1 (start 1, step 2)', '—'), ('db2 (start 2, step 2)', '—')]))
a, b = [], []
for i in range(3):
    a.append(1 + 2 * i); b.append(2 + 2 * i)
    S2.add(f'Both keep counting: db1 → {a[-1]}, db2 → {b[-1]}. Unique, with no coordination.',
           mp('IDs handed out', [('db1 (start 1, step 2)', ', '.join(map(str, a))), ('db2 (start 2, step 2)', ', '.join(map(str, b)))]))
S2.add('Problems: adding a 3rd server breaks the step-of-2 pattern; IDs from different servers do not follow time order (db2 may be far ahead); one slow server means gaps.',
       mp('IDs handed out', [('db1 (start 1, step 2)', ', '.join(map(str, a))), ('db2 (start 2, step 2)', ', '.join(map(str, b))), ('db3 ?', 'needs step 3: renumber all')], {'db3 ?': 'bad'}))
d_multi = diagram('multi-master', 'Multi-master auto-increment', '2 databases, step 2', S2)

# ---------------------------------------------------------------- ticket server flow
NODES = [node('a', 'Web server A', 70, 40), node('b', 'Web server B', 270, 40, w=116), node('t', 'Ticket server', 170, 170, 'db', w=120)]
S3 = Steps()
play_flow(S3, NODES, [
    H(1, 'a', 't'), H(2, 't', 't', note='next = 1001'), H(3, 't', 'a', reply=True), H(4, 'b', 't'), H(5, 't', 't', note='next = 1002'), H(6, 't', 'b', reply=True),
], 'ticket server',
    'Ticket server: one database with a single auto-increment counter hands out IDs to everyone.',
    ['Web server A asks for an ID.', 'The ticket server bumps its counter to 1001.', 'It returns 1001 to A.',
     'Web server B asks for an ID.', 'Counter → 1002.', 'It returns 1002 to B. Simple and numeric, but every ID passes through one box: a bottleneck and a single point of failure.'])
d_ticket = diagram('ticket', 'Ticket server', 'one shared counter', S3)

chapter = {
    'slug': 'unique-id-generator', 'title': 'Design a Unique ID Generator in Distributed Systems', 'kind': 'design',
    'blurb': 'Hand out unique, numeric, time-sortable 64-bit IDs from many machines without asking each other.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Database auto-increment does not work across many servers. We need IDs that are unique, numeric, fit in 64 bits, roughly ordered by time, and generated fast everywhere.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'Need: 10,000+ IDs per second overall. A Snowflake machine can mint {per_ms:,} per millisecond (~4 million/s).',
                     f'41 bits of milliseconds cover about {years:.0f} years from a custom epoch.']},
        {'heading': 'Options',
         'bullets': ['Multi-master auto-increment (step k): simple, but hard to add servers and not time-ordered.',
                     'UUID: generated locally, no coordination, but 128 bits, not numeric-friendly; v4 is random (v7 is time-ordered, still 128 bits).',
                     'Ticket server: one counter service; simple, but a bottleneck and single point of failure.',
                     'Snowflake: timestamp + datacenter + machine + sequence. Fits all requirements; the usual answer.']},
        {'heading': 'Watch out for', 'bullets': ['Clock sync (NTP) and clocks moving backwards.', 'Assigning unique machine IDs.', 'Tuning bit widths to your scale.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Why not just use database auto-increment?',
         'a': 'One database is a bottleneck and a single point of failure, and separate databases each counting from 1 produce duplicates.'},
        {'id': 'c02', 'q': 'How does multi-master auto-increment avoid collisions, and why is it awkward?',
         'a': 'Each of k servers starts at a different offset and steps by k (1, 3, 5… and 2, 4, 6…). Adding or removing servers changes k, and IDs are not ordered by time across servers.', 'diagram': 'multi-master'},
        {'id': 'c03', 'q': 'What is good and bad about UUIDs here?',
         'a': 'Good: generated anywhere with no coordination; collisions are practically impossible. Bad: 128 bits (too long for a 64-bit requirement), may contain letters; the usual v4 is random, so not time-ordered and poor for B-tree indexes (UUIDv7 fixes the ordering, not the size).'},
        {'id': 'c04', 'q': 'What is a ticket server?',
         'a': 'A single service (often one database) that hands out increasing numbers. Easy and numeric, but a single point of failure; running two brings back sync problems.', 'diagram': 'ticket'},
        {'id': 'c05', 'q': 'Describe the Snowflake ID layout.',
         'a': '1 sign bit, 41-bit millisecond timestamp, 5-bit datacenter ID, 5-bit machine ID, 12-bit sequence number.', 'diagram': 'snowflake'},
        {'id': 'c06', 'q': 'How many IDs per second can one Snowflake machine produce, and what happens beyond that?',
         'a': f'{per_ms:,} per millisecond (12-bit sequence), about 4 million per second. If the sequence runs out within a millisecond, wait for the next millisecond.'},
        {'id': 'c07', 'q': 'Why use a custom epoch for the timestamp?',
         'a': f'Counting from a recent date (instead of 1970) keeps the number small, so 41 bits last ~{years:.0f} years from launch.', 'diagram': 'snowflake'},
        {'id': 'c08', 'q': 'What breaks if a machine\'s clock goes backwards?',
         'a': 'It could reissue timestamps already used and create duplicates. Refuse to generate (or wait) until the clock passes the last timestamp; keep clocks synced with NTP.'},
        {'id': 'c09', 'q': 'How would you tune the bit layout for a different system?',
         'a': 'Trade bits between parts: fewer datacenter/machine bits and more sequence bits for a few very busy machines; more timestamp bits for a longer lifetime.'},
    ],
    'design': {
        'prompt': 'Design a unique ID generator for a large distributed system.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What properties do the IDs need?',
             'bullets': ['Unique; numeric; fits in 64 bits; ordered by creation time (roughly).', 'Generated without a central bottleneck; 10,000+ per second overall, low latency.']},
            {'title': 'API and data model', 'prompt': 'What does a caller see?',
             'bullets': ['next_id() → int64, as a library inside each service or a small local daemon.', 'Config per machine: datacenter id, machine id (from a registry like ZooKeeper or deployment config).']},
            {'title': 'High-level design', 'prompt': 'Compare the options and pick one.',
             'bullets': ['Multi-master, UUID and ticket server each miss a requirement.', 'Snowflake: timestamp | datacenter | machine | sequence, generated locally.'], 'diagram': 'snowflake'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'What can go wrong?',
             'bullets': ['Clock drift and backwards jumps: NTP, refuse to go back in time.', 'Sequence overflow: wait for the next millisecond.',
                         'Bit allocation tuned to site/machine counts and burst rate.', 'High availability: no shared state, so any machine can fail alone.']},
        ],
    },
    'diagrams': [d_snow, d_multi, d_ticket],
}

write_catalog()
save_chapter(chapter)
