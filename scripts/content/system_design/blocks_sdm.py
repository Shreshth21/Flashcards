"""Nine building blocks adapted from system-design-mastery (MIT, Copyright (c) 2026 Mannie).

The explanations and flashcards in that repo were used as source material and rewritten in this
app's style; the diagrams are drawn here by running each mechanism. Called from blocks.py.
"""
import hashlib

from sdlib import H, Steps, arr, diagram, graph, grid, intervals, mp, node, play_flow, text

CREDIT = {'text': 'Adapted from system-design-mastery (MIT)', 'url': 'https://github.com/mannietech15/system-design-mastery'}


def add_all(block, R, C, chapters):
    def add(*args, **kw):
        chapters.append(block(*args, credit=CREDIT, **kw))

    # ---------------------------------------------------------------- circuit breaker
    S = Steps()
    pos = {'closed': ('CLOSED', 0, 0), 'open': ('OPEN', 3.2, 0), 'half': ('HALF-OPEN', 1.6, 1.7)}
    E = [('closed', 'open'), ('open', 'half'), ('half', 'closed')]
    MIN_CALLS, RATE = 5, 0.5
    window = []

    def sm(state, edge=None, note=None):
        return graph(pos, E, {state: 'active'}, {edge: 'active'} if edge else None, {state: note} if note else None, directed=True, label='breaker state')

    def win():
        return arr(window or ['·'], {i: ('bad' if v == '✗' else 'good') for i, v in enumerate(window)}, label=f'last calls (trip at ≥{int(RATE * 100)}% failures, min {MIN_CALLS})')

    S.add('The order service calls the payments service through a breaker. CLOSED: calls go through and outcomes are counted.', sm('closed'), win())
    for i, ok in enumerate([True, False, False, False, False], 1):
        window.append('✓' if ok else '✗')
        fails = window.count('✗')
        rate = fails / len(window)
        if len(window) >= MIN_CALLS and rate >= RATE:
            S.add(f'Call {i} times out. {fails} of {len(window)} failed ({int(rate * 100)}%), past the threshold: the breaker trips OPEN.', sm('open', ('closed', 'open')), win())
        else:
            S.add(f'Call {i} {"succeeds" if ok else "times out after 2 s"}. {fails} of {len(window)} failed so far' + (' (too few calls to judge yet).' if len(window) < MIN_CALLS else '.'), sm('closed'), win())
    S.add('OPEN: new calls fail fast with a fallback ("payment pending") in microseconds. Payments gets no traffic, so it has room to recover.', sm('open', note='fail fast'), text('rejected without calling', '37 calls in 30 s'))
    S.add('After the open period (30 s, plus random jitter), the breaker goes HALF-OPEN and lets a few trial calls through.', sm('half', ('open', 'half'), 'trial calls'), arr(['?', '?'], label='trial calls'))
    S.add('Both trials succeed, so the breaker CLOSES and normal traffic resumes. A failed trial would have sent it straight back to OPEN.', sm('closed', ('half', 'closed')), arr(['✓', '✓'], {0: 'good', 1: 'good'}, label='trial calls'))
    add('circuit-breaker', 'Circuit breaker', 'Stop calling a dependency that is failing, so it can recover and you don\'t fail with it.',
        [R('The problem', ['A slow or dead dependency ties up your threads and connections while you wait on it, until your own service fails too. Retries make it worse: they add load to the thing that is already struggling.']),
         R('How it works', bullets=['CLOSED: calls pass through; the breaker counts recent failures (timeouts, connection errors, 5xx).',
                                    'Past a failure-rate threshold, with a minimum number of calls, it trips OPEN: calls fail fast and return a fallback.',
                                    'After an open period it goes HALF-OPEN and lets a few trial calls through. All succeed → CLOSED; any fails → OPEN again.']),
         R('Trade-offs', bullets=['Tuning matters: too sensitive trips on noise, too lax never trips.', 'You need a sensible fallback (cached data, "try later", a queue).',
                                  'Many instances with identical timers probe in sync; add jitter.']),
         R('Where it is used', ['Every call to another service or third-party API: client libraries (Resilience4j) or a service-mesh sidecar (Envoy).'])],
        [C('What problem does a circuit breaker solve?', 'Cascading failure: a failing dependency ties up your threads and retries keep it down. The breaker stops calls you already know will fail.', diagram='breaker',
           follow=('Why not just use timeouts?', 'Timeouts limit each call; a breaker stops making the calls at all, so no time or threads are spent on them.')),
         C('Walk through the three states.', 'CLOSED counts failures; OPEN fails fast with a fallback; HALF-OPEN lets a few trial calls through to test recovery.', diagram='breaker',
           follow=('A trial call fails in HALF-OPEN. Then what?', 'Straight back to OPEN for another full open period. It closes only when the trials succeed.')),
         C('Which errors should count as failures?', 'Timeouts, connection errors and 5xx responses: they say the dependency itself is unhealthy, whoever is calling it.', ['Not 4xx: those are the caller\'s mistakes, not the dependency\'s.'],
           follow=('Why does the breaker need a minimum number of calls?', 'With little traffic, one or two failures would look like 100% and trip it on noise.')),
         C('How do breakers and retries work together?', 'Retry only while the breaker is closed, within a retry budget. When it is open, don\'t retry: return the fallback.',
           follow=('What is a retry budget?', 'A cap on retries as a share of normal traffic (say 10%), so retries can never multiply the load on a struggling service.')),
         C('Where do you put the breaker?', 'On the caller\'s side: in a client library or a sidecar, so load is shed before it reaches the dependency.',
           follow=('100 instances trip together. What happens on recovery?', 'They all half-open at the same moment and probe together. Random jitter on the open period spreads the probes out.'))],
        [diagram('breaker', 'Closed → open → half-open', 'payments timing out', S)],
        [('notification-system', 'Third-party push and email providers fail; stop hammering them and retry later from the queue.'),
         ('scale-from-zero', 'Once a system is split into services, each call between them needs one.')])

    # ---------------------------------------------------------------- Bloom filter
    M, K = 16, 3

    def hashes(w):
        return sorted({int(hashlib.md5(f'{i}:{w}'.encode()).hexdigest(), 16) % M for i in range(K)})

    added = []
    for w in ['alice', 'bob', 'erin', 'grace', 'heidi', 'ivan']:
        if len(hashes(w)) == K and len(added) < 2:
            added.append(w)
    bits = [0] * M
    S = Steps()

    def bits_panel(marks=None, label='bit array (16 bits)'):
        return arr(bits[:], marks, label=label)

    S.add(f'A Bloom filter is a bit array plus {K} hash functions. Everything starts at 0.', bits_panel())
    for w in added:
        h = hashes(w)
        for i in h:
            bits[i] = 1
        S.add(f'Add "{w}": its {K} hashes are positions {", ".join(map(str, h))}. Set those bits to 1.', bits_panel({i: 'active' for i in h}))
    absent = next(w for w in [f'user{n}' for n in range(500)] if len(hashes(w)) == K and any(bits[i] == 0 for i in hashes(w)))
    h = hashes(absent)
    S.add(f'Check "{absent}": positions {", ".join(map(str, h))}. At least one is 0, so it is definitely not in the set. No database read needed.', bits_panel({i: ('bad' if bits[i] == 0 else 'window') for i in h}), text('answer', 'definitely not present'))
    fp = next(w for w in [f'user{n}' for n in range(5000)] if len(hashes(w)) == K and all(bits[i] for i in hashes(w)) and w not in added)
    h = hashes(fp)
    S.add(f'Check "{fp}": positions {", ".join(map(str, h))} are all 1, set by other keys. The filter says "maybe present": a false positive, caught by the real lookup.', bits_panel({i: 'found' for i in h}), text('answer', 'maybe present → check the store'))
    add('bloom-filter', 'Bloom filter', 'Answer "have I seen this?" in a little memory, with no false negatives.',
        [R('The problem', ['Checking a huge set (billions of seen URLs, keys on disk) needs too much memory or a slow lookup each time. Most lookups are for things that aren\'t there.']),
         R('How it works', bullets=[f'A bit array of m bits and k hash functions.', 'Add: set the k bits the item hashes to.',
                                    'Check: if any of its k bits is 0, it was never added. If all are 1, it was probably added.']),
         R('Trade-offs', bullets=['False positives, never false negatives; the rate depends on bits per key.', 'About 10 bits per key gives roughly 1% false positives.',
                                  'No delete: clearing a bit could hide another key. Rebuild, or use a counting variant.']),
         R('Where it is used', ['In front of disk lookups in databases (Cassandra, RocksDB), crawlers\' "seen URL" checks, and cheap pre-checks like "is this username taken?".'])],
        [C('How does a Bloom filter work?', 'A bit array plus k hashes. Adding sets k bits; a check needs all k set. It can say "maybe" wrongly, but never "no" wrongly.', diagram='bloom',
           follow=('Why can\'t you delete from it?', 'Bits are shared between keys, so clearing one could make another key look absent: a false negative.')),
         C('Size a filter for 1 billion keys at 1% error.', 'About 9.6 bits per key with 7 hash functions: 9.6 billion bits, roughly 1.2 GB. Far less than storing the keys themselves.',
           follow=('Only half that memory?', 'About 4.8 bits per key gives roughly 10% false positives. Decide whether 10× more extra lookups is acceptable.')),
         C('Where does it go in a database\'s read path?', 'Before each on-disk file lookup. Each file has its own filter in memory, and a "no" skips reading that file entirely.',
           follow=('Does it help a range scan?', 'No. It only answers "is this exact key here?", so a range scan still reads every file that could hold the range.')),
         C('Why is the false-positive rate higher than designed?', 'It now holds more keys than it was sized for, the hash functions are poor, or someone feeds it crafted keys.',
           follow=('How do you fix an overfull filter?', 'You can\'t lower its error in place: rebuild a bigger one, or add a new filter for new keys and check both.')),
         C('Bloom filter or a cache of known misses?', 'A miss cache is exact but costs memory per key; a Bloom filter covers every absent key in fixed memory, with some false positives.')],
        [diagram('bloom', 'Adding and checking', f'{M} bits, {K} hashes', S)],
        [('web-crawler', 'A "seen URL" filter skips URLs already crawled without a database read.'),
         ('key-value-store', 'Each on-disk table has a filter, so reads skip tables that can\'t hold the key.')])

    # ---------------------------------------------------------------- distributed lock
    S = Steps()
    NODES = [node('lock', 'Lock service', 70, 140, w=112), node('b', 'Worker B', 270, 50, w=104), node('db', 'Storage', 270, 140, 'db', w=112), node('a', 'Worker A', 270, 230, w=104)]
    tok = mp('storage: last token', [('report-row', 'none')])
    play_flow(S, NODES,
              [H(1, 'a', 'lock'), H(2, 'lock', 'a', reply=True), H(3, 'a', 'a', note='GC pause'), H(4, 'b', 'lock'), H(5, 'lock', 'b', reply=True), H(6, 'b', 'db'), H(7, 'a', 'db')],
              None,
              'Two workers want to run the nightly report job. Only one may write at a time.',
              ['Worker A asks for the lock: a lease with a 30 s expiry.', 'Granted, with fencing token 33.', 'A freezes for 40 s (a long GC pause), so its lease expires without it noticing.',
               'The lease is free, so Worker B asks for the lock.', 'Granted, with the next token: 34.', 'B writes with token 34. Storage records 34 as the latest token.',
               'A wakes up and writes with token 33. Storage sees 33 < 34 and rejects the stale write.'],
              extras={6: ([mp('storage: last token', [('report-row', '34')], {'report-row': 'good'})], {}),
                      7: ([mp('storage: last token', [('report-row', '34 (rejected 33)')], {'report-row': 'bad'})], {})})
    add('distributed-lock', 'Distributed lock', 'Let only one machine do something at a time, and stay safe when a holder stalls.',
        [R('The problem', ['Several instances may try the same exclusive job (a nightly run, one resource update). A lock held in one process\'s memory means nothing to the others.']),
         R('How it works', bullets=['Acquire a lease from a shared lock service (etcd, ZooKeeper, Redis) with a time-to-live; renew it while working.',
                                    'Release only if you still hold it (compare-and-delete).', 'Each grant comes with an increasing fencing token; storage rejects writes with an older token.']),
         R('Trade-offs', bullets=['A paused holder can outlive its lease; without fencing, two writers overlap.', 'The lock service is a dependency that can fail; use a consensus-backed one for correctness.',
                                  'Often avoidable: idempotent work or one owner per key needs no lock.']),
         R('Where it is used', ['Single-runner jobs, leader leases, and guarding updates to shared resources that can\'t be partitioned.'])],
        [C('Design a lock so one instance runs the nightly job.', 'A lease with a time-to-live from a lock service, renewed while working, and released with compare-and-delete.', diagram='fencing',
           follow=('What if the holder pauses past its lease?', 'Another worker gets the lock and both write. Fencing tokens let storage refuse the stale one.')),
         C('Why not check "do I still hold it?" before writing?', 'The holder can pause after the check and before the write; the check and write aren\'t atomic.',
           follow=('Then what makes it safe?', 'A fencing token checked by the storage itself on every write.')),
         C('How does a SQL database check fencing tokens?', 'Keep last_token on the row and update only WHERE last_token ≤ :token. Zero rows updated means a newer holder already wrote.'),
         C('What lease length would you pick?', 'Long enough to renew comfortably (renew at about a third), short enough that a crash doesn\'t stall work long. Then add fencing.',
           follow=('Renewal fails. What should the holder do?', 'Assume it has lost the lock and stop before the lease ends.')),
         C('Is a distributed lock the right tool at all?', 'Often not. Prefer idempotent work, or give each item a single owner (partition by key). Use locks only for truly exclusive work.',
           follow=('When does partitioning beat a lock?', 'When an account\'s work can always go to the same worker (hash its ID), so no two workers ever touch it.'))],
        [diagram('fencing', 'Lease and fencing token', 'a stalled worker', S)],
        [('rate-limiter', 'Concurrent counter updates need atomic operations or a lock to avoid race conditions.')])

    # ---------------------------------------------------------------- leader election
    S = Steps()
    pos = {i: (f'n{i}', x, y) for i, (x, y) in enumerate([(1.6, 0), (3.2, 1.1), (2.6, 2.8), (0.6, 2.8), (0, 1.1)], 1)}
    E = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1), (1, 3), (1, 4), (2, 4), (2, 5), (3, 5)]
    terms = {i: 1 for i in pos}
    timeouts = {2: 230, 3: 160, 4: 290, 5: 210}

    def g(marks=None, em=None, notes=None):
        return graph(pos, E, marks, em, notes or {i: f't{terms[i]}' for i in pos}, label='5 nodes (note = term)')

    S.add('n1 is leader in term 1 and sends heartbeats. Followers that hear nothing for their election timeout start an election.', g({1: 'found'}, {(1, j): 'done' for j in (2, 3, 4, 5)}))
    S.add('n1 crashes. Heartbeats stop.', g({1: 'bad'}))
    S.add('Each follower waits a random timeout (150–300 ms). n3\'s is shortest (160 ms), so it times out first.', g({1: 'bad', 3: 'active'}, notes={i: (f'{timeouts[i]} ms' if i in timeouts else 'down') for i in pos}))
    terms[3] = 2
    S.add('n3 becomes a candidate: term 2, votes for itself, asks the others for their vote.', g({1: 'bad', 3: 'active'}, {(3, j) if (3, j) in E else (j, 3): 'active' for j in (2, 4, 5)}))
    for j in (2, 4, 5): terms[j] = 2
    S.add('n2, n4 and n5 haven\'t voted in term 2, so each grants its one vote. 4 of 5 is a majority.', g({1: 'bad', 3: 'active', 2: 'good', 4: 'good', 5: 'good'}, {(3, j) if (3, j) in E else (j, 3): 'good' for j in (2, 4, 5)}))
    S.add('n3 is leader for term 2 and starts sending heartbeats, which reset everyone\'s timer.', g({1: 'bad', 3: 'found'}, {(3, j) if (3, j) in E else (j, 3): 'done' for j in (2, 4, 5)}))
    S.add('n1 recovers, still thinking it leads term 1. It sees term 2 in n3\'s heartbeat and steps down to follower.', g({3: 'found', 1: 'window'}, {(1, 3): 'active'}, {**{i: f't{terms[i]}' for i in pos}, 1: 't1 → t2'}))
    add('leader-election', 'Leader election', 'Pick exactly one node to coordinate, and replace it quickly when it fails.',
        [R('The problem', ['Many designs need one node in charge (the primary database, a scheduler). If it dies, another must take over, without two leaders acting at once.']),
         R('How it works', bullets=['The leader sends heartbeats. A follower that hears none for its election timeout becomes a candidate.',
                                    'It increases the term and asks for votes. Each node votes once per term; a majority wins.',
                                    'Random timeouts stop everyone running at once. A node seeing a higher term steps down.']),
         R('Trade-offs', bullets=['Shorter timeouts mean faster failover but more false elections during pauses.', 'Needs a majority: 3 nodes survive 1 failure, 5 survive 2.',
                                  'An old leader may still act until it notices; anything it writes to should check the term (fencing).']),
         R('Where it is used', ['Database failover, coordination services (ZooKeeper, etcd), Raft-based stores, and lease-based leaders in Bigtable or Kafka controllers.'])],
        [C('How do nodes elect a leader?', 'A follower that misses heartbeats starts an election in a new term. Each node votes once per term; a majority wins.', diagram='election',
           follow=('Why random timeouts?', 'With equal timeouts, everyone starts an election at once and splits the vote, over and over.')),
         C('Can two nodes be leader at the same time?', 'Two can believe it, in different terms, during a partition. Only one can reach a majority, so only one can get work done.',
           follow=('What does the old leader do on seeing a newer term?', 'It steps down to follower at once; anything external should check the term to refuse it.')),
         C('Why use an odd number of nodes?', 'A majority of 4 is 3, so 4 nodes tolerate 1 failure, the same as 3, with more machines and votes.',
           follow=('Why not 2 nodes?', 'A majority of 2 is 2: losing either one stops the cluster.')),
         C('How fast is failover, and what sets it?', 'About the election timeout plus one voting round. Shorter timeouts fail over faster but trigger false elections.',
           follow=('How do you choose the timeout?', 'Several times the heartbeat interval, and longer than the pauses you really see (GC, network blips).')),
         C('How else can you elect a leader?', 'All candidates try to take the same lease in a lock service; the holder leads, renews it, and stops when it can\'t.')],
        [diagram('election', 'Electing a new leader', 'n1 crashes', S)],
        [('scale-from-zero', 'When the primary database fails, a replica is promoted to take its place.'),
         ('chat-system', 'A coordination service (ZooKeeper) underpins service discovery for chat servers.')])

    # ---------------------------------------------------------------- write-ahead log
    S = Steps()
    log = []
    state = {}

    def log_panel(marks=None):
        return mp('log on disk', log[:] or [('·', 'empty')], marks)

    def state_panel(marks=None, label='data in memory'):
        return mp(label, sorted(state.items()) or [('·', 'empty')], marks)

    S.add('A database keeps data in memory and in data files. Every change is first appended to a log.', log_panel(), state_panel())
    for lsn, (k, v) in enumerate([('x', '1'), ('y', '7')], 1):
        log.append((f'#{lsn}', f'set {k}={v} · fsynced'))
        S.add(f'Write "set {k}={v}": append record #{lsn} and fsync it to disk.', log_panel({f'#{lsn}': 'active'}), state_panel())
        state[k] = v
        S.add(f'Only now acknowledge the client, then apply it in memory.', log_panel(), state_panel({k: 'good'}))
    log.append(('#3', 'set x=9 · torn'))
    S.add('Write "set x=9": the machine loses power halfway through appending #3. It was never fsynced or acknowledged.', log_panel({'#3': 'bad'}), state_panel())
    state.clear()
    S.add('Restart: memory is empty.', log_panel({'#3': 'bad'}), state_panel(label='data after restart'))
    for lsn, k, v in [(1, 'x', '1'), (2, 'y', '7')]:
        state[k] = v
        S.add(f'Replay record #{lsn}: its checksum is valid, so apply it.', log_panel({f'#{lsn}': 'done'}), state_panel({k: 'good'}, 'data after restart'))
    log.pop()
    S.add('Record #3 fails its checksum and is last in the log, so it is a torn write: cut it off. Nothing acknowledged was lost.', log_panel(), state_panel(label='data after restart'))
    add('write-ahead-log', 'Write-ahead log', 'Make writes survive crashes: log the change durably before acknowledging it.',
        [R('The problem', ['Data in memory vanishes in a crash, and updating data files in place is slow and can be left half-done.']),
         R('How it works', bullets=['Append each change to a log file and fsync it before telling the client "done".', 'Apply the change in memory; write data files later in the background.',
                                    'On restart, replay the log. A partial last record (checksum fails) was never acknowledged, so cut it off.',
                                    'Checkpoint: save a snapshot, then truncate the log so recovery stays fast.']),
         R('Trade-offs', bullets=['An fsync per write is slow; group commit batches several writes per fsync.', 'The log grows until checkpointed.',
                                  'Mid-log corruption means data damage: stop and restore from a replica, don\'t truncate.']),
         R('Where it is used', ['Every serious database (PostgreSQL, MySQL, RocksDB, Cassandra\'s commit log), message brokers, and replication, which ships the log to followers.'])],
        [C('How does a database avoid losing committed data?', 'Append each change to a log and fsync it before acknowledging the client. After a crash, replay the log to rebuild state.', diagram='wal',
           follow=('Why is that faster than writing data files?', 'Log appends are sequential and small; data-file updates are random and may rewrite whole pages.')),
         C('What is a torn write, and how do you detect it?', 'A crash mid-append leaves a partial last record. A length and checksum per record reveal it; cut it off.', diagram='wal',
           follow=('Bad checksum in the middle of the log?', 'That is corruption, not a crash: stop, alert, and recover from a replica or backup.')),
         C('fsync on every write is too slow. Options?', 'Group commit (many writes share one fsync), faster durable storage, or relaxed durability for data that may be lost.',
           follow=('What does group commit cost?', 'A little latency per write, waiting for its batch; throughput rises a lot.')),
         C('Why does recovery get slower over time?', 'The log keeps growing, and replay reads all of it. Checkpoint: make a snapshot durable, then truncate the log before it.',
           follow=('Truncate before the snapshot is durable?', 'A crash between the two loses both. Make the snapshot durable first.')),
         C('How can the log drive replication?', 'Stream log records to followers, which apply them in the same order. Each follower then holds an exact copy of the data.',
           follow=('When do you acknowledge the client?', 'After the leader\'s fsync (async: may lose recent writes on failover) or after a follower confirms (sync: slower, safer).'))],
        [diagram('wal', 'Crash and recovery', 'three writes, one torn', S)],
        [('key-value-store', 'Writes go to a commit log first, then to the in-memory table.')])

    # ---------------------------------------------------------------- Raft
    S = Steps()
    NODES5 = ['n1', 'n2', 'n3', 'n4', 'n5']
    logs = {n: [] for n in NODES5}
    commit = 0

    def rg(marks=None, note=''):
        cells = [['', '1', '2', '3']] + [[n + (' ★' if n == 'n1' else ''), *[(logs[n][i] if i < len(logs[n]) else '') for i in range(3)]] for n in NODES5]
        m = {}
        for r, n in enumerate(NODES5, 1):
            for c in range(len(logs[n])):
                m[(r, c + 1)] = 'found' if c < commit else 'window'
        m.update(marks or {})
        return grid(cells, m, label=f'logs (★ leader) · commit index {commit}{note}')

    S.add('Five nodes keep the same log of commands. n1 is the leader; clients send writes only to it.', rg())
    logs['n1'].append('x=1')
    S.add('Client: set x=1. The leader appends it to its own log. Not committed yet: one copy can be lost.', rg({(1, 1): 'active'}))
    for n in ['n2', 'n3']:
        logs[n].append('x=1')
    S.add('The leader sends it with its next heartbeat. n2 and n3 store it; n4 is slow and n5 is cut off.', rg({(2, 1): 'active', (3, 1): 'active'}))
    commit = 1
    S.add('3 of 5 nodes store it: a majority. The leader marks it committed, applies it and replies "done" to the client.', rg())
    logs['n1'].append('y=2')
    logs['n2'].append('y=2')
    S.add('Client: set y=2. Only n1 and n2 have it so far: 2 of 5, not a majority, so the client waits.', rg({(1, 2): 'active', (2, 2): 'active'}))
    logs['n3'].append('y=2')
    logs['n4'] += ['x=1', 'y=2']
    commit = 2
    S.add('n3 and the slow n4 catch up. 4 of 5 now hold y=2, so it commits too.', rg({(3, 2): 'active', (4, 1): 'active', (4, 2): 'active'}))
    logs['n5'] += ['x=1', 'y=2']
    S.add('n5\'s link heals. The leader finds where their logs agree (the start) and sends it everything after that.', rg({(5, 1): 'active', (5, 2): 'active'}))
    add('raft', 'Raft consensus', 'Keep several machines\' copies of a log identical, so committed writes survive crashes.',
        [R('The problem', ['A single leader can crash right after accepting a write, and a new leader must already have every write the old one confirmed. Machines also get cut off from each other.']),
         R('How it works', bullets=['Every node keeps a log of commands, applied in order. Only the leader takes writes.',
                                    'The leader sends new entries to followers with each heartbeat; a follower accepts only if its log matches up to that point.',
                                    'An entry is committed once a majority stores it; only then is the client told "done".',
                                    'Nodes vote only for candidates whose log is at least as up to date as their own, so every new leader has all committed entries.']),
         R('Trade-offs', bullets=['Each write waits for a majority round trip.', '2f + 1 nodes tolerate f failures: 3 or 5 is typical.',
                                  'Reads from followers can be stale; fresh reads go through the leader with a majority check.']),
         R('Where it is used', ['etcd (behind Kubernetes), Consul, CockroachDB, TiKV and Kafka\'s KRaft; ZooKeeper uses a similar protocol.'])],
        [C('How does Raft replicate a write?', 'The leader appends it, sends it to followers, and commits once a majority stores it. Then it applies it and replies.', diagram='raft',
           follow=('When can the client be told "done"?', 'Only after commit, never after the leader\'s local append.')),
         C('Why can\'t a node with a stale log become leader?', 'Voters refuse candidates whose log is less up to date. Committed entries are on a majority, which overlaps any electing majority.',
           follow=('What does "more up to date" mean?', 'Compare the term of each log\'s last entry; if equal, the longer log wins.')),
         C('The leader crashes right after appending a write. Lost?', 'Yes, but it was never committed or acknowledged, so no promise was broken. The client retries.',
           follow=('How do you make the retry safe?', 'Send an ID with each command, so a retried command is never applied twice.')),
         C('Two leaders during a partition: what stops corruption?', 'Only the side with a majority can commit. The other leader\'s entries never commit and are discarded after healing.'),
         C('How many nodes in a Raft cluster?', '2f + 1 to tolerate f failures, usually 3 or 5. More nodes make every write wait for a bigger majority.',
           follow=('How do you serve fresh (linearizable) reads?', 'Have the leader confirm it is still leader with a majority before answering; plain follower reads may be stale.'))],
        [diagram('raft', 'Replicating and committing', '5 nodes, two writes', S)],
        [('chat-system', 'ZooKeeper, used for service discovery, keeps its state consistent with a Raft-like protocol.'),
         ('scale-from-zero', 'Consensus-based stores make database failover safe without losing confirmed writes.')])

    # ---------------------------------------------------------------- full-text search
    import math
    docs = {1: 'red running shoes', 2: 'blue running shoes', 3: 'red dress', 4: 'running socks', 5: 'trail running shoes', 6: 'running shorts', 7: 'running shoes sale red', 8: 'light running shoes'}
    postings = {}
    for d, t in docs.items():
        for w in t.split():
            postings.setdefault(w, []).append(d)
    N = len(docs)
    avg = sum(len(t.split()) for t in docs.values()) / N

    def bm25(d, q, k1=1.2, b=0.75):
        words = docs[d].split()
        score = 0
        for w in q:
            tf = words.count(w)
            df = len(postings.get(w, []))
            idf = math.log(1 + (N - df + 0.5) / (df + 0.5))
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(words) / avg))
        return score

    S = Steps()
    q = ['red', 'running', 'shoes']
    pl = lambda marks=None: mp('postings (word → documents)', [(w, ', '.join(map(str, postings[w]))) for w in q], marks)
    S.add('Eight product titles are indexed: each word maps to the sorted list of documents containing it.', mp('documents', [(str(d), t) for d, t in docs.items()]))
    S.add(f'Query "red running shoes" reads three postings lists instead of every document.', pl({w: 'active' for w in q}))
    order = sorted(q, key=lambda w: len(postings[w]))
    cur = set(postings[order[0]])
    S.add(f'Start from the shortest list ("{order[0]}": {len(postings[order[0]])} docs): the answer can\'t be longer than it.', pl({order[0]: 'active'}), text('candidates', sorted(cur)))
    for w in order[1:]:
        cur &= set(postings[w])
        S.add(f'Intersect with "{w}" ({len(postings[w])} docs): keep only candidates that are also in its list.', pl({w: 'active'}), text('candidates', sorted(cur)))
    ranked = sorted(cur, key=lambda d: -bm25(d, q))
    S.add('Rank with BM25: rare words count more, and long titles are damped. The shortest exact match comes first.',
          mp('BM25 score', [(f'doc {d}', f'{bm25(d, q):.2f} · "{docs[d]}"') for d in ranked], {f'doc {ranked[0]}': 'found'}))
    add('search', 'Full-text search', 'Find and rank documents by their words, fast, across millions of them.',
        [R('The problem', ['Scanning every document for a word is far too slow, and "which match is best?" matters as much as "which match?".']),
         R('How it works', bullets=['Tokenize text into words and build an inverted index: word → sorted list of documents.',
                                    'AND queries intersect the lists, starting from the shortest; OR queries merge them.',
                                    'Rank with BM25: rare words weigh more, repeats count less and less, long documents are damped.',
                                    'Shard by document: every shard searches its part, a coordinator merges the top results.']),
         R('Trade-offs', bullets=['New documents become searchable after a short refresh, not instantly.', 'Deletes are tombstones until segments merge.',
                                  'Phrase search needs word positions, which grows the index.']),
         R('Where it is used', ['Product and site search, log search, and anything built on Elasticsearch, OpenSearch or Lucene.'])],
        [C('Design search for an online shop.', 'Inverted index over titles and descriptions, intersect postings for AND queries, rank with BM25, then add business signals (stock, sales).', diagram='search',
           follow=('How does a new product become searchable?', 'Buffer new documents into a small new index that is refreshed every second or so.')),
         C('Why is a query with a rare word fast?', 'Its postings list is short and the answer can\'t be longer than it, so intersect starting from the shortest list.', diagram='search',
           follow=('And an OR query on common words?', 'The opposite: its answer can be as long as all lists combined, so it is the expensive case.')),
         C('What does BM25 add over counting matches?', 'Rare words weigh more, repeated words saturate, and long documents are damped, so keyword stuffing doesn\'t win.'),
         C('The index doesn\'t fit on one machine. How do you split it?', 'By document: each shard indexes some documents, queries go to all shards, and their top results are merged.',
           follow=('Why does one slow shard matter?', 'Every query waits for all shards, so the slowest one sets the response time.')),
         C('Trie or inverted index?', 'A trie answers "words starting with this prefix" (autocomplete); an inverted index answers "documents containing these words" (search).')],
        [diagram('search', 'Intersect and rank', '"red running shoes"', S)],
        [('search-autocomplete', 'Autocomplete uses a trie over queries; full search uses an inverted index over documents.'),
         ('web-crawler', 'Crawled pages are what a search engine\'s index is built from.')])

    # ---------------------------------------------------------------- distributed tracing
    spans = [(0, 180, 'GET /checkout'), (4, 18, 'auth'), (20, 58, 'cart'), (20, 150, 'pricing'), (28, 142, 'pricing → db'), (150, 178, 'payment')]
    S = Steps()
    S.add('A checkout takes 180 ms, but each service\'s own dashboard looks fine. Tracing shows where the time goes.', intervals([spans[0]], {0: 'active'}, label='trace 4bf9… (ms)'), text('header passed on every call', 'traceparent: 00-4bf9…-…-01'))
    for i in range(1, len(spans)):
        S.add(f'"{spans[i][2]}" records a span: start, end, and its parent span, all under the same trace ID.', intervals(spans[:i + 1], {i: 'active'}, label='trace 4bf9… (ms)'))
    crit = [0, 3, 4, 5]
    S.add('Critical path: what the request actually waited for. pricing → db (114 ms) dominates; cart ran in parallel and cost the user nothing.', intervals(spans, {i: ('found' if i in crit else 'muted') for i in range(len(spans))}, label='trace 4bf9… (ms)'))
    add('tracing', 'Distributed tracing', 'Follow one request across many services to see where its time goes.',
        [R('The problem', ['A request crosses many services. Each one\'s metrics can look healthy while the whole request is slow, and logs on different machines can\'t be lined up by time.']),
         R('How it works', bullets=['The first service creates a trace ID and passes it on every call (the traceparent header).',
                                    'Each unit of work records a span: name, start, end and parent span.', 'A collector assembles spans into a waterfall; the critical path shows what to speed up.']),
         R('Trade-offs', bullets=['Tracing every request is expensive: sample.', 'Head sampling is cheap and uniform; tail sampling keeps every slow or failed trace but must buffer spans.',
                                  'One service that drops the header breaks the trace in two.']),
         R('Where it is used', ['Any microservice system: OpenTelemetry with Jaeger, Zipkin, Tempo or a vendor backend.'])],
        [C('A request is slow but every dashboard looks fine. Why?', 'Use distributed tracing: pass a trace ID, record spans, and read the waterfall and its critical path.', diagram='trace',
           follow=('How does the trace ID travel?', 'In a request header (traceparent), added by each caller and read by each callee.')),
         C('What is the critical path, and why does it matter?', 'The chain of work the request actually waited on. Only speeding that up helps; parallel work that ends early doesn\'t.', diagram='trace'),
         C('Head or tail sampling?', 'Head: cheap, decided up front, uniform. Tail: decided after the trace ends, so every error and slow trace is kept, at a buffering cost.'),
         C('Some traces stop at one service. Why?', 'Something isn\'t passing the trace context on: a service without instrumentation, or a queue or thread pool inside one.',
           follow=('How do you trace through a message queue?', 'Put the trace context in the message metadata; the consumer starts its span with that as parent.')),
         C('Why not correlate logs by timestamp?', 'Clocks differ between machines and thousands of requests overlap. A shared trace ID is the only reliable key.',
           follow=('How do logs and traces fit together?', 'Write the trace ID into every log line, so a slow span leads straight to its logs.'))],
        [diagram('trace', 'One checkout, six spans', 'GET /checkout · 180 ms', S)],
        [])

    # ---------------------------------------------------------------- authorization
    S = Steps()
    NODES = [node('u', 'User B', 70, 60, 'client', w=104), node('api', 'API', 70, 200, w=104), node('db', 'Database', 270, 200, 'db', w=112)]
    play_flow(S, NODES,
              [H(1, 'u', 'api'), H(2, 'api', 'db'), H(3, 'db', 'api', reply=True), H(4, 'api', 'api', note='X ≠ Y → deny'), H(5, 'api', 'u', reply=True)],
              None,
              'User B (company Y) is signed in. They change an invoice ID in the URL to one belonging to company X.',
              ['GET /invoices/42 with B\'s valid session. Authentication passes: we know who B is.', 'The API loads invoice 42.',
               'It belongs to company X.', 'The policy check compares the invoice\'s company with B\'s company (taken from the session, never the request): X ≠ Y.',
               'Respond 404, as if it didn\'t exist, so B learns nothing about X\'s invoices.'])
    add('authorization', 'Authorization', 'Check, on every request, that this user may do this action to this object.',
        [R('The problem', ['Signing in proves who someone is, not what they may touch. An API that loads any object by ID leaks other users\' data (an IDOR bug) even with perfect login.']),
         R('How it works', bullets=['On every access, check who (user, their company or tenant), what (read, edit, delete) and which object.',
                                    'Put the check in one place every data access passes through (shared loader, middleware, the query itself).',
                                    'Take the tenant from the session, never from the request; filter list and search results by the same rule.']),
         R('Trade-offs', bullets=['403 reveals that the object exists; 404 hides it.', 'Caching decisions is fast but lets revoked access live until expiry.',
                                  'Roles (RBAC), attributes (ABAC) and relationships (ReBAC, sharing) suit different needs; most systems mix them.']),
         R('Where it is used', ['Every multi-user or multi-tenant API; Google Zanzibar for relationship-based sharing across products.'])],
        [C('Authentication vs authorization?', 'Authentication proves who the user is; authorization decides what they may do to a specific object.', diagram='authz',
           follow=('Which status codes go with each?', '401 when not authenticated; 403 when not allowed, or 404 if even the object\'s existence is secret.')),
         C('What is an IDOR bug?', 'An endpoint loads an object by the ID in the request without checking the user may access it, so changing the ID leaks others\' data.', diagram='authz',
           follow=('How do you find them?', 'Two test users from different companies: request A\'s objects as B on every endpoint, automated.')),
         C('Do random IDs (UUIDs) fix IDOR?', 'No. They stop guessing, but IDs leak through shared links, logs and history. You still need the check.'),
         C('Where should the authorization check live?', 'In one place every access passes through: a shared loader, middleware, or the query. Not copied into each handler.',
           follow=('And list or search endpoints?', 'Filter them by the same policy; a search returning another company\'s rows is the same bug.')),
         C('RBAC, ABAC or ReBAC?', 'Roles for coarse permissions, attributes for context (same company, owner), relationships for sharing. Real systems mix them.')],
        [diagram('authz', 'An IDOR attempt, refused', 'GET /invoices/42', S)],
        [('google-drive', 'Every file read checks ownership or sharing before returning it.'),
         ('news-feed', 'Posts are filtered by who is allowed to see them before they reach a feed.')])
