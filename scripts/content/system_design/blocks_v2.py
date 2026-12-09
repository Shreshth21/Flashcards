"""Building blocks added with Volume 2 (numbered 122+), and the Volume 2 chapters that use the older blocks.
Called from blocks.py. All wording and diagrams are original."""
from sdlib import Steps, arr, diagram, mp, text

# Older blocks → Volume 2 chapters that rely on them (merged into their usedIn by blocks.py).
EXTRA_USED = {
    'caching': [('proximity-service', 'The geo index and business details are served from cache.'),
                ('hotel-reservation', 'Room inventory is cached for searches; bookings re-check the database.'),
                ('leaderboard', 'The whole leaderboard lives in Redis, an in-memory store.')],
    'cdn': [('google-maps', 'Pre-rendered map tiles are served from CDN edges.')],
    'load-balancing': [('proximity-service', 'Routes search and business requests to separate stateless services.')],
    'message-queues': [('metrics-monitoring', 'Kafka buffers metric points between collectors and the database.'),
                       ('ad-click-aggregation', 'Kafka carries raw clicks in and aggregated counts out.'),
                       ('email-service', 'Outgoing and incoming queues absorb slow servers and spam spikes.'),
                       ('payment-system', 'Wallet, ledger and analytics updates are sent asynchronously.')],
    'replication': [('message-queue', 'Each partition has a leader and in-sync followers.'),
                    ('object-storage', 'Objects are copied across racks and zones, or erasure-coded.')],
    'sharding': [('hotel-reservation', 'Shard by hotel_id when one database is not enough.'),
                 ('leaderboard', 'Shard by score range or user hash when one Redis is not enough.'),
                 ('digital-wallet', 'Accounts are spread over many shards, so transfers cross them.')],
    'consistency': [('digital-wallet', 'A transfer must be all-or-nothing across two shards (2PC, TC/C, saga).')],
    'blob-storage': [('object-storage', 'The whole chapter: designing the object store itself.'),
                     ('email-service', 'Message bodies and attachments are kept in object storage.'),
                     ('google-maps', 'Map tiles and routing tiles are files in object storage.')],
    'indexes': [('proximity-service', 'A geohash index turns a radius search into a prefix lookup.')],
    'realtime': [('nearby-friends', 'Every phone keeps a WebSocket; updates are pushed to friends.'),
                 ('email-service', 'New mail is pushed to open web clients over WebSocket.')],
    'write-ahead-log': [('message-queue', 'Each partition is an append-only log of segment files.'),
                        ('object-storage', 'Small objects are appended into large files, like a log.'),
                        ('stock-exchange', 'Every sequenced event is appended to an event store for replay.')],
    'raft': [('digital-wallet', 'The event list is replicated with Raft so a node failure loses nothing.'),
             ('message-queue', 'A Raft controller (or ZooKeeper) tracks brokers and partition leaders.')],
    'search': [('email-service', 'Mail is indexed per user for full-text search.')],
    'leader-election': [('message-queue', 'Each partition has one leader; a new one is chosen from the in-sync replicas.'),
                        ('stock-exchange', 'A hot backup takes over when the primary matching engine fails.')],
}


def add_all(block, R, C, chapters):
    # ---------------------------------------------------------------- geospatial indexes
    S = Steps()
    S.add('Points on a map need an index where nearby points sit close together. Plain indexes on latitude and longitude each find a huge band of the world.',
          text('query', 'restaurants within 500 m of 12.9756, 77.6066'))
    S.add('Geohash: split the world into a grid recursively and name each cell with a string; nearby points share a prefix. Search the cell plus its 8 neighbours.',
          arr(['NW', 'N', 'NE', 'W', 'tdr1vf', 'E', 'SW', 'S', 'SE'], {4: 'active'}, label='9 cells', indices=False))
    S.add('Quadtree: split a square into 4 only where it holds too many points, so dense cities get small cells and empty areas stay big.',
          mp('quadtree leaves', [('city centre', '4 levels deep, ~100 places each'), ('countryside', '1 big cell')]))
    S.add('Google S2 maps the sphere onto a curve (Hilbert) and gives cells 64-bit IDs; good for arbitrary regions such as geofences.',
          mp('choose', [('geohash', 'simple strings, easy to store and update'), ('quadtree', 'adapts to density, in memory'), ('S2', 'precise regions, geofencing')]))
    chapters.append(block(
        'geospatial', 'Geospatial indexes', 'Find what is near a point fast: geohash, quadtrees and S2.',
        [R('What it is', ['An index over 2-D locations that keeps nearby points together, so "within 500 m" becomes a few lookups instead of a scan.']),
         R('Options', bullets=['Geohash: recursive grid cells named by strings; prefix = area.', 'Quadtree: split a cell into 4 when it is crowded.',
                               'S2: cells on a sphere along a Hilbert curve, with 64-bit IDs.']),
         R('Trade-offs', bullets=['Edges: neighbours can sit in a different cell, so search the 8 around it.', 'A fixed grid wastes cells on empty areas; a quadtree is harder to update.'])],
        [C('Why can\'t two ordinary indexes on latitude and longitude answer "nearby" well?', 'Each finds a whole band of the world; intersecting two huge bands is slow. You need nearby points stored together.', diagram='geo'),
         C('How does geohash represent a location?', 'Halve the world again and again, alternating longitude and latitude, and encode the choices as base-32 characters. Longer strings mean smaller cells.', diagram='geo'),
         C('Why search neighbouring cells?', 'A point near a cell edge can be metres from places in the next cell, which may share no prefix.', diagram='geo'),
         C('Geohash vs quadtree?', 'Geohash: fixed grid, plain strings, easy to store and update. Quadtree: adapts cell size to density, built in memory, slower to update.')],
        [diagram('geo', 'Geospatial index options', 'a 500 m search', S)],
        [('proximity-service', 'The core of the chapter: geohash or quadtree for radius search.'),
         ('nearby-friends', 'Geohash channels let users see nearby strangers, not just friends.'),
         ('google-maps', 'Tiles and routing tiles are addressed by grid position and zoom.')]))

    # ---------------------------------------------------------------- time-series databases
    S = Steps()
    S.add('A time series is one metric with one set of labels: (timestamp, value) points, appended in time order.', arr(['62', '64', '61', '90', '88', '63'], label='cpu % every 10 s'))
    S.add('Writes are constant appends; queries ask for a range of time, filtered by labels, often aggregated.', text('query', 'avg(cpu{region="ap-south-1"}) over the last hour, per minute'))
    S.add('Compression: store differences between neighbouring timestamps and values, which are tiny.', arr(['10:00:00', '+10', '+10', '+10'], label='timestamps', indices=False))
    S.add('Downsample old data (10 s → 1 min → 1 h) and delete past retention.', mp('retention', [('7 days', '10 s'), ('30 days', '1 min'), ('1 year', '1 h')]))
    chapters.append(block(
        'time-series', 'Time-series databases', 'Store and query timestamped measurements: heavy appends, range queries, compression.',
        [R('What it is', ['A database built for (timestamp, value) points grouped into series by name and labels: InfluxDB, Prometheus, TimescaleDB.']),
         R('Why not a normal database', bullets=['Constant high-volume appends.', 'Queries by time range and label, aggregated.', 'Old data is downsampled and expired.']),
         R('Watch out', bullets=['High-cardinality labels (user_id) create millions of series.', 'Late points may arrive after data was downsampled.'])],
        [C('What makes a workload a fit for a time-series database?', 'Timestamped measurements written continuously and queried by time range and labels, usually aggregated.', diagram='tsdb'),
         C('How do time-series databases compress data so well?', 'Consecutive timestamps and values differ by small amounts, so storing differences (delta encoding) takes a few bits each.', diagram='tsdb'),
         C('What is downsampling?', 'Replacing old fine-grained points with coarser aggregates (1-minute averages instead of 10-second points) to save space.'),
         C('Why is label cardinality dangerous?', 'Every distinct label combination is a separate series; a label like request_id explodes the series count.')],
        [diagram('tsdb', 'How a time-series DB stores data', 'one CPU series', S)],
        [('metrics-monitoring', 'Every metric point is written to and queried from a time-series DB.'),
         ('ad-click-aggregation', 'Per-minute click counts per ad are a time series.'),
         ('stock-exchange', 'Candlestick charts are price series per symbol per interval.')]))

    # ---------------------------------------------------------------- stream processing
    S = Steps()
    S.add('Stream processing computes results continuously over events as they arrive, instead of in nightly batches.', arr(['ad1', 'ad2', 'ad1', 'ad3', 'ad1'], label='clicks arriving', indices=False))
    S.add('Windows group an endless stream into finite chunks. Tumbling: fixed, back-to-back. Sliding: overlapping. Session: split by gaps in activity.',
          mp('windows', [('tumbling', 'clicks per minute'), ('sliding', 'last 5 min, every minute'), ('session', 'a user\'s visit')]))
    S.add('Use event time (when it happened). A watermark says how long to wait for late events before closing a window.', mp('late click', [('happened', '10:00:50'), ('arrived', '10:01:20'), ('counted in', '10:00 window')]))
    S.add('State is checkpointed with input offsets, so after a crash the job resumes with each event counted once.', text('checkpoint', 'counts + Kafka offsets, saved together'))
    chapters.append(block(
        'stream-processing', 'Stream processing', 'Compute results continuously over endless event streams: windows, event time, exactly-once.',
        [R('What it is', ['Jobs (Flink, Kafka Streams, Spark Streaming) that read events from a log such as Kafka and keep running aggregates, joins and alerts up to date.']),
         R('Key ideas', bullets=['Windows: tumbling, sliding, session.', 'Event time and watermarks for late data.', 'Checkpoints of state plus offsets for exactly-once results.']),
         R('Trade-offs', bullets=['Longer watermarks: more accurate, slower results.', 'Stream-only (Kappa) vs stream plus batch reconciliation (Lambda).'])],
        [C('Tumbling vs sliding window?', 'Tumbling windows are fixed and don\'t overlap (per minute). Sliding windows overlap and move forward (last 5 minutes, updated every minute).', diagram='stream'),
         C('Event time vs processing time?', 'Event time is when the event happened; processing time is when the job saw it. Event time is correct even when events arrive late.', diagram='stream'),
         C('What is a watermark?', 'A rule for how long to wait for late events before a window is closed and emitted.'),
         C('How does a stream job avoid double counting after a crash?', 'It checkpoints its state and input offsets together; on restart it rolls back to the checkpoint and resumes from those offsets.')],
        [diagram('stream', 'Stream processing basics', 'ad clicks', S)],
        [('ad-click-aggregation', 'Clicks are counted per ad in one-minute event-time windows.'),
         ('metrics-monitoring', 'Consumers and alert rules work over the incoming stream of points.'),
         ('google-maps', 'Traffic and ETA come from processing the stream of location updates.')]))

    # ---------------------------------------------------------------- idempotency
    S = Steps()
    S.add('Networks fail after the work is done but before the answer arrives. The caller can\'t tell, so it retries.', text('charge ₹2,499', 'sent … timeout'))
    S.add('An idempotency key, chosen by the caller, travels with every attempt.', mp('request', [('key', 'pay_8f2'), ('amount', '₹2,499')]))
    S.add('The server stores the key with the result. A repeat with the same key returns the stored result instead of doing the work again.',
          mp('processed keys', [('pay_8f2', 'charged, result #771')], {'pay_8f2': 'good'}))
    S.add('Storing the key in the same transaction as the work (a unique column) makes it safe even under concurrent retries.', text('reservation table', 'reservation_id UNIQUE'))
    chapters.append(block(
        'idempotency', 'Idempotency', 'Make retries safe: doing a request twice has the same effect as doing it once.',
        [R('What it is', ['An operation is idempotent if repeating it changes nothing further. For non-idempotent actions (charge, book), an idempotency key from the caller makes them safe to retry.']),
         R('How it works', bullets=['The client generates a key per logical action and sends it on every retry.', 'The server records the key with the outcome, atomically with the work.',
                                    'A repeated key returns the saved outcome.']),
         R('Why it matters', bullets=['Retries are the only cure for timeouts.', 'At-least-once delivery + idempotency = exactly-once effect.'])],
        [C('What does "idempotent" mean for an API?', 'Calling it several times with the same input has the same effect as calling it once.', diagram='idem'),
         C('How does an idempotency key prevent a double charge?', 'Every retry carries the same key; the server sees it was already processed and returns the stored result instead of charging again.', diagram='idem'),
         C('Who generates the idempotency key, and when?', 'The client, once per logical action (when the checkout page opens), and reuses it on every retry.'),
         C('How do you get exactly-once processing from a queue?', 'Accept at-least-once delivery and make the consumer idempotent: dedupe by message or business ID.')],
        [diagram('idem', 'Retrying safely with an idempotency key', 'a timed-out charge', S)],
        [('payment-system', 'Every call to the PSP carries the payment\'s idempotency key.'),
         ('hotel-reservation', 'The reservation_id from the client is the booking\'s unique key.'),
         ('digital-wallet', 'Transfer commands carry an ID so retries never move money twice.'),
         ('ad-click-aggregation', 'Clicks are deduplicated by event ID before counting.')]))

    # ---------------------------------------------------------------- double-entry ledger
    S = Steps()
    S.add('Every movement of money is recorded as two entries of the same amount: a debit on one account and a credit on another.',
          mp('ledger', [('buyer', 'debit ₹2,499'), ('seller', 'credit ₹2,499')]))
    S.add('So the sum of all entries is always zero. Anything else means a bug, and you can see exactly where.', text('sum of entries', '−2,499 + 2,499 = 0'))
    S.add('Entries are never edited or deleted. A refund is new entries in the opposite direction.', mp('refund', [('seller', 'debit ₹2,499'), ('buyer', 'credit ₹2,499')]))
    S.add('A balance is the sum of an account\'s entries, so it can always be recomputed and audited.', mp('balances', [('buyer', '0'), ('seller', '0')]))
    chapters.append(block(
        'ledger', 'Double-entry ledger', 'Record every money movement as balancing debits and credits that are never edited.',
        [R('What it is', ['An append-only record where each transaction has entries that sum to zero: money leaves one account and enters another.']),
         R('Why use it', bullets=['Mistakes show up as imbalances.', 'Full audit history: balances are derived from entries.', 'Corrections are new entries, never edits.']),
         R('In practice', bullets=['Store entries in a relational DB with transactions.', 'Reconcile with banks and PSPs regularly.'])],
        [C('What is double-entry bookkeeping?', 'Each transaction is recorded as a debit and a credit of equal amount on two accounts, so all entries sum to zero.', diagram='ledger'),
         C('How do you fix a wrong ledger entry?', 'Never edit or delete it: add new entries that reverse or correct it, keeping the history.', diagram='ledger'),
         C('Why do payment systems prefer a ledger to updating balances in place?', 'Balances become derived data you can recompute and audit; any imbalance points to an error.')],
        [diagram('ledger', 'Double-entry bookkeeping', 'a ₹2,499 purchase and refund', S)],
        [('payment-system', 'Every pay-in and pay-out is recorded as balancing entries.'),
         ('digital-wallet', 'A transfer debits one account and credits another.'),
         ('stock-exchange', 'Trades move cash and shares between accounts for settlement.')]))

    # ---------------------------------------------------------------- event sourcing
    S = Steps()
    S.add('Instead of storing only the current state, store the events that led to it, in order.', arr(['A→B 30', 'A→B 50'], label='event list', indices=False))
    S.add('A command is validated against current state; if valid it becomes an event and is applied.', mp('command', [('A→B 40', 'rejected: A has ₹20')], {'A→B 40': 'bad'}))
    S.add('Replaying events from the start (or from a snapshot) rebuilds the state at any moment.', mp('replayed state', [('A', 20), ('B', 80)], {'A': 'good', 'B': 'good'}))
    S.add('Read models (CQRS) are built from the events, each shaped for its queries: balances, statements, reports.', mp('read models', [('balances', 'current'), ('statement', 'per month')]))
    chapters.append(block(
        'event-sourcing', 'Event sourcing', 'Store the events, derive the state: full history, replay, and read models.',
        [R('What it is', ['State is the result of applying an append-only list of events in order. The events are the source of truth.']),
         R('Benefits', bullets=['Perfect audit history; rebuild any past state.', 'Deterministic replay fixes bugs and feeds new read models (CQRS).']),
         R('Costs', bullets=['Replay gets slow: take snapshots.', 'Changing event formats needs versioning.', 'Reads need separate models.'])],
        [C('What is event sourcing?', 'Storing the sequence of events that changed state, and deriving the current state by applying them in order.', diagram='es'),
         C('Command vs event?', 'A command is a request that may be rejected (transfer ₹40). An event is a fact that already happened and was validated (A→B ₹30).', diagram='es'),
         C('How do you avoid replaying millions of events at startup?', 'Save snapshots of state periodically and replay only the events after the latest one.'),
         C('How does event sourcing relate to CQRS?', 'Writes append events; separate read models are built from those events, each optimised for its queries.')],
        [diagram('es', 'Event sourcing', 'transfers between A and B', S)],
        [('digital-wallet', 'Balances are derived from validated transfer events.'),
         ('stock-exchange', 'Sequenced events let a backup replay into an identical order book.'),
         ('ad-click-aggregation', 'Raw click events are kept so counts can be recomputed.')]))
