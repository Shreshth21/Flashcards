"""Microservices, Kafka and Redis. Checked against the Kafka and Redis docs and microservices.io."""
from techlib import card, topic

MICRO = topic(
    'ms-patterns', 'Microservices patterns', 'Microservices',
    'When to split, sync vs async, saga, outbox, idempotency, circuit breaker, timeouts and retries, tracing.',
    'PF',
    [
        ('Trade-off', [
            'You gain separate deploys, scaling and teams. You pay with network failures, harder data consistency and more to run.',
            'Start with a well-structured monolith. Split when teams or scaling needs get in each other\'s way.',
            'Split by business area (orders, payments), and give each service its own data.',
        ]),
        ('Data across services', [
            'No shared transaction. A saga is a chain of local ones, with compensating steps if one fails.',
            'Outbox: save the change and the event in one database transaction, then publish the event.',
        ]),
        ('Staying up', [
            'Every remote call: a timeout, limited retries with backoff and jitter, and a circuit breaker.',
            'Only retry what is idempotent.',
        ]),
    ],
    [
        ('Choreography', 'Services react to each other\'s events; no one in charge.'),
        ('Orchestration', 'One coordinator tells each service what to do next.'),
        ('Compensation', 'Undo by a new action: refund, release the seat.'),
        ('Circuit breaker', 'Closed → open after many failures → half-open to test.'),
        ('Bulkhead', 'Separate pools, so one slow dependency can\'t use every thread.'),
        ('Service discovery', 'Find instances by name: DNS in Kubernetes, or Eureka.'),
        ('Correlation ID', 'One id per request, passed along and logged everywhere.'),
        ('BFF', 'A backend for one frontend, combining calls for it.'),
    ],
    [
        card('Monolith vs microservices: how do you decide?',
             'A monolith is simpler to build, test, deploy and debug, and has real transactions. Microservices pay off when several teams need to release separately or parts need very different scaling. Splitting too early gives you a distributed monolith: all of the cost, none of the freedom.'),
        card('How do you keep data consistent across services?',
             'With a saga: each service does its own local transaction and triggers the next one. If a step fails, compensating transactions undo the earlier ones, for example refund the payment and release the stock. The result is eventually consistent, so the order shows as "pending" meanwhile.',
             fu=('Choreography or orchestration?', 'Choreography suits a few simple steps. With more steps, an orchestrator makes the flow easier to see, change and debug.')),
        card('What problem does the outbox pattern solve?',
             'Saving to the database and publishing an event are two writes, and a crash between them leaves them out of step. With an outbox, you insert the event into an outbox table in the same transaction as the change. A separate process reads that table (polling, or change data capture such as Debezium) and publishes. It may publish twice, so consumers must be idempotent.'),
        card('How do you make a consumer or endpoint idempotent?',
             'Give every request or event a unique id. Record processed ids in the same transaction as the work, and skip any you\'ve seen. A unique constraint on the id handles two arriving at once. Or make the operation naturally repeatable, such as "set status to PAID".'),
        card('What does a circuit breaker do?',
             'It watches calls to a dependency. After too many failures it opens, and calls fail at once or use a fallback, which protects your threads and gives the other side room to recover. After a while it lets a few through (half-open) and closes if they work. In Spring: Resilience4j.'),
        card('How should retries be done safely?',
             'Retry only idempotent calls and only temporary errors (timeouts, 503, 429). Use few attempts, exponential backoff and random jitter, and respect Retry-After. Retry at one layer only: three layers with three tries each can turn one request into 27.'),
        card('Synchronous calls vs events?',
             'Use a call when you need the answer now, such as checking a price. Use events when others only need to know that something happened, such as sending an email after an order. Events decouple services and absorb spikes, but add delay, duplicates and harder debugging.'),
    ],
)

KAFKA = topic(
    'kafka', 'Kafka', 'Microservices',
    'Topics and partitions, consumer groups, ordering, delivery guarantees, replication, lag, dead letters.',
    'PF',
    [
        ('Model', [
            'A topic is a log split into partitions. Events are appended and kept for a set time, not deleted when read.',
            'Same key → same partition → order kept. There is no order across partitions.',
            'In a consumer group, each partition goes to one consumer. So partitions are the limit on parallel consumers.',
        ]),
        ('Reliability', [
            'Each partition has a leader and followers. acks=all waits for every in-sync replica.',
            'Usual setup: replication factor 3, min.insync.replicas 2, acks=all.',
            'Default thinking: at least once. Expect duplicates and make consumers idempotent.',
        ]),
    ],
    [
        ('Offset', 'A consumer\'s position in a partition.'),
        ('ISR', 'In-sync replicas: the copies that are caught up.'),
        ('acks=0 / 1 / all', 'Don\'t wait · leader only · all in-sync replicas.'),
        ('Rebalance', 'Partitions are shared out again when consumers join or leave.'),
        ('Lag', 'How far behind a group is. The number to alert on.'),
        ('Compaction', 'Keeps at least the latest event per key.'),
        ('KRaft', 'Kafka\'s own metadata quorum. ZooKeeper is gone since 4.0.'),
        ('DLT', 'Dead-letter topic: where events go after repeated failures.'),
    ],
    [
        card('Topic, partition, consumer group: how do they fit together?',
             'A topic is split into partitions, spread over brokers. Producers append to a partition chosen by the key. Within a group, each partition is read by exactly one consumer, so a group shares the work. Different groups each get every event.'),
        card('How do you guarantee order in Kafka?',
             'Order is kept only inside a partition. Use a key, such as the order id, so related events land in the same partition. Keep the idempotent producer on so retries can\'t reorder. Remember that adding partitions changes which partition a key maps to.'),
        card('You have 6 partitions and 8 consumers in a group. What happens?',
             'Two consumers sit idle, because a partition is read by only one consumer in the group. For more parallelism, add partitions, or process faster inside each consumer.'),
        card('At most once, at least once, exactly once?',
             'Commit the offset before processing: at most once, so a crash loses events. Commit after: at least once, so a crash repeats them. Exactly once is available within Kafka (read, process, write back) using transactions. Once you touch an outside system, use at least once plus an idempotent consumer.'),
        card('Why can acks=all still lose data, and how do you prevent it?',
             'acks=all waits for the in-sync replicas, but that set can shrink to the leader alone. Set min.insync.replicas to 2 with replication factor 3: writes then fail when there aren\'t two copies, and you keep working with one broker down.'),
        card('Consumer lag keeps growing. What do you do?',
             'Processing is slower than arrival. Find out why first: a slow database or API call, a poison message being retried, or frequent rebalances. Then make processing faster (batch, parallelise), add consumers up to the number of partitions, and add partitions if needed.'),
        card('One bad message keeps failing. How do you handle it?',
             'Don\'t block the partition forever. Retry a few times with a delay, then send it to a dead-letter topic with the error and move on. Alert on that topic, and have a way to replay. If order matters, also hold back later events for the same key.'),
        card('Kafka vs RabbitMQ?',
             'Kafka is a log: events stay, many groups read at their own pace, replay is possible, and throughput is very high. RabbitMQ is a classic broker: flexible routing and per-message acknowledgement, and messages normally disappear once handled. Event streams suit Kafka; task queues often suit RabbitMQ.'),
    ],
)

REDIS = topic(
    'redis', 'Redis', 'Redis',
    'Data types, cache-aside, expiry and eviction, stampedes, persistence, locks, cluster.',
    'PF',
    [
        ('What it is', [
            'An in-memory data store: very fast, and more than strings (hashes, lists, sets, sorted sets, streams).',
            'Commands run one at a time, so each is atomic. One slow command, such as KEYS *, blocks everyone.',
        ]),
        ('As a cache', [
            'Cache-aside: read the cache; on a miss read the database and store it with a TTL; on a write, delete the key.',
            'Set maxmemory and an eviction policy such as allkeys-lru.',
        ]),
        ('Safety', [
            'Persistence: RDB snapshots, an AOF log, or both. Replication is asynchronous, so a failover can lose the last writes.',
            'Cluster splits keys over 16,384 slots.',
        ]),
    ],
    [
        ('String', 'Cached JSON, counters (INCR).'),
        ('Hash', 'An object\'s fields.'),
        ('Set / Sorted set', 'Unique items · ranked by score: leaderboards, rate limits.'),
        ('Stream', 'An append-only log with consumer groups.'),
        ('Pub/Sub', 'At most once: if you aren\'t listening, you miss it.'),
        ('noeviction', 'When full, writes that need memory fail.'),
        ('SET k v NX PX 30000', 'Set only if absent, expire in 30 s: the base of a lock.'),
        ('SCAN, not KEYS', 'Walks keys in small steps without blocking.'),
    ],
    [
        card('Why is Redis fast?',
             'Data lives in memory, the data structures are simple and efficient, and commands run on one main thread, so there are no locks to fight over. Much of the rest is network time, which pipelining cuts by sending many commands in one round trip.'),
        card('Explain cache-aside. Why delete on write and not update?',
             'Read: try the cache; on a miss load from the database and store with a TTL. Write: update the database, then delete the key. Deleting is safer: two writers updating the cache can finish in the wrong order and leave an old value there. A TTL limits any staleness that slips through.'),
        card('What is a cache stampede and how do you prevent it?',
             'A popular key expires and thousands of requests hit the database at once. Fixes: let only one request rebuild it (a short lock), refresh it just before it expires, or serve the old value while refreshing. Add random jitter to TTLs so keys don\'t all expire together.',
             fu=('And cache penetration?', 'Requests for things that don\'t exist always miss. Cache the "not found" briefly, or check a Bloom filter first.')),
        card('RDB vs AOF?',
             'RDB saves a snapshot now and then: compact and quick to restart, but you lose what came after the last one. AOF logs every write: with the default fsync every second you lose about one second, but files are bigger. You can use both. For a pure cache, you may need neither.'),
        card('How do you build a distributed lock with Redis, and what can go wrong?',
             'SET key randomValue NX PX 30000. To release, delete the key only if it still holds your value, checked atomically with a script. Risk: if you pause longer than the expiry, someone else gets the lock while you still think you have it. For correctness, also use a fencing token or a database constraint.'),
        card('Is a Redis transaction like a SQL one?',
             'No. MULTI/EXEC runs a queue of commands together with nothing in between, but there\'s no rollback: if one fails while running, the others still apply. Use WATCH for optimistic locking, or a Lua script for read-then-write logic.'),
        card('How do you build a leaderboard or a rate limiter?',
             'Leaderboard: a sorted set, with ZADD to set scores, ZRANGE … REV for the top and ZREVRANK for a rank. Simple rate limiter: INCR a key per user and minute, and set an expiry on the first hit. Do both steps in a script so a crash can\'t leave a key that never expires.'),
    ],
)

TOPICS = [MICRO, KAFKA, REDIS]
