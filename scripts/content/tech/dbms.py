"""
Database internals and theory, the part beyond writing SQL (which is in sql.py).
The full lessons live at learn.shreshthverma.com/dbms. Checked against the PostgreSQL and MySQL docs and by running
the examples on PostgreSQL 16.
"""
from techlib import card, topic

COURSE = 'https://learn.shreshthverma.com/dbms/'

DESIGN = topic(
    'dbms-design', 'Keys and normal forms', 'DBMS',
    'DBMS vs files, superkey to foreign key, ER modelling, functional dependencies, BCNF, lossless splits.',
    'PFS',
    [
        ('Why a DBMS', [
            'Many users at once, all-or-nothing changes, crash recovery, fast lookups, rules and access rights.',
            'SQL is declarative: you say what you want, the planner finds how. So an index never changes a query.',
        ]),
        ('Keys', [
            'Superkey: identifies a row. Candidate key: a minimal one. Primary key: the candidate you choose.',
            'Surrogate key (id, UUID) as primary key, plus UNIQUE on the natural key.',
        ]),
        ('Normal forms', [
            'X → Y: the same X always comes with the same Y. X is the determinant.',
            'The key (1NF), the whole key (2NF), nothing but the key (3NF). BCNF: every determinant is a superkey.',
        ]),
    ],
    [
        ('Schema / instance', 'The structure · the data in it right now.'),
        ('DDL, DML, DCL, TCL', 'Structure · data · rights · transactions.'),
        ('One to many', 'Foreign key on the "many" side.'),
        ('Many to many', 'A table in between, with both keys.'),
        ('Weak entity', 'Identified only together with its owner, like an order line.'),
        ('Anomalies', 'Update, insert, delete: what repeated facts cause.'),
        ('Lossless split', 'The join gives exactly the original back.'),
        ('NULL', 'Unknown. NULL = NULL isn\'t true; NOT IN with a NULL returns nothing.'),
    ],
    [
        card('Superkey vs candidate key vs primary key?',
             'A superkey is any set of columns that identifies a row. A candidate key is a minimal one: remove a column and it no longer does. The primary key is the candidate key you pick; the others are alternate keys and should be UNIQUE.'),
        card('What\'s the difference between 3NF and BCNF?',
             'BCNF says every determinant must be a superkey. 3NF allows one exception: the determined column may be part of a candidate key. Example: each teacher teaches one course, and a student has one teacher per course. teacher → course breaks BCNF but not 3NF.',
             fu=('Why not always use BCNF?', 'A split into BCNF is always lossless, but it can lose a dependency, so a rule can no longer be checked inside one table. 3NF can always keep both.')),
        card('What is a lossless decomposition, and how do you check it?',
             'Joining the parts gives back exactly the original rows, no extra ones. For a split in two, the shared columns must be a key of at least one part. Otherwise the join invents rows.'),
        card('What is a functional dependency?',
             'X → Y means that rows with the same X always have the same Y, such as customer_id → city. It\'s a rule about the real world, not something you can prove from the current data. Normal forms are defined with it.'),
        card('Natural or surrogate primary key? Number or UUID?',
             'Surrogate in most cases: natural values like an email can change. Keep a UNIQUE constraint on the natural key. Numbers are small and insert in order. UUIDs can be made anywhere and reveal nothing; prefer version 7, because random ones scatter inserts over the whole index.', co='PF'),
        card('Why enforce rules in the database when the app already checks them?',
             'Two requests can both check that an email is free and both insert; only a UNIQUE constraint stops that. Scripts and other services also skip the app\'s checks. Keep the app check for a friendly message, and the constraint for safety.'),
    ],
    lessons=[('What a database system does', COURSE + 'what-a-dbms-does'), ('Tables, keys and relationships', COURSE + 'tables-and-keys'), ('Normalization', COURSE + 'normalization')],
)

ENGINE = topic(
    'dbms-engine', 'Inside the engine', 'DBMS',
    'Pages and buffer pool, B+ tree vs B tree, join algorithms, the planner and its statistics, LSM trees.',
    'PF',
    [
        ('Storage', [
            'Tables are made of pages (8 KB in Postgres, 16 KB in InnoDB). A database always reads whole pages.',
            'The buffer pool caches pages in memory. A changed one is dirty and is written out later.',
            'Query cost is mostly the number of pages touched.',
        ]),
        ('Finding and joining', [
            'A B+ tree is flat: hundreds of keys per page, so 3 to 4 levels even for many millions of rows.',
            'The planner estimates row counts from statistics and picks the cheapest plan. Bad estimate, bad plan.',
        ]),
    ],
    [
        ('Heap vs clustered table', 'Rows anywhere (Postgres) · sorted by primary key (InnoDB).'),
        ('Row vs column store', 'Whole rows together, OLTP · each column together, OLAP.'),
        ('Nested loop', 'Few rows, with an index on the inner side.'),
        ('Hash join', 'Large, unsorted inputs; only for =.'),
        ('Merge join', 'Both sides already sorted.'),
        ('Index-only scan', 'The index holds everything the query needs.'),
        ('Skip scan', 'Postgres 18+: can use (a, b) for b alone if a has few values.'),
        ('LSM tree', 'Write to memory, flush sorted files, merge them later.'),
    ],
    [
        card('B tree vs B+ tree?',
             'In a B+ tree, only the leaves hold the data or row pointers; inner pages hold just keys. So more keys fit per page and the tree is flatter. The leaves are also linked, so a range is one lookup and then a walk. That\'s why databases use it.'),
        card('Why not use a binary tree or a hash table as the index?',
             'A binary tree with a million entries is about 20 levels deep, and each could be a page read; a B+ tree needs about 3. A hash is fast for = but has no order, so no ranges, sorting or prefix search.'),
        card('Nested loop vs hash join vs merge join?',
             'Nested loop: for each outer row, look up matches; best with few rows and an index. Hash join: build a hash table from the smaller input, then scan the larger one; best for big unsorted inputs and only for equality. Merge join: walk two sorted inputs together.'),
        card('How does the planner choose a plan, and why does it sometimes choose badly?',
             'It lists possible scans, join orders and join methods, estimates the cost of each from table statistics, and takes the cheapest. It goes wrong when the row estimates are off: old statistics, or columns that depend on each other. Compare estimated with actual rows in EXPLAIN ANALYZE, then run ANALYZE or add statistics.'),
        card('Why can a search by email be slower than one by id in InnoDB?',
             'The table itself is the primary key tree. A secondary index stores the primary key, not the row\'s address, so the search goes through two trees: first email to id, then id to row. It also means a long primary key makes every index bigger.'),
        card('B+ tree vs LSM tree?',
             'A B+ tree changes pages in place: good, predictable reads. An LSM tree writes to memory and a log, flushes sorted files, and merges them in the background: excellent for heavy writes, but a read may check several files, so Bloom filters skip most of them. Postgres and InnoDB use the first; Cassandra and RocksDB the second.'),
    ],
    lessons=[('How data lies on disk', COURSE + 'storage'), ('Indexes', COURSE + 'indexes'), ('How a query runs', COURSE + 'query-plans')],
)

CONC = topic(
    'dbms-concurrency', 'Concurrency and recovery', 'DBMS',
    'Lost update, write skew, serializability, two-phase locking, MVCC, deadlock handling, WAL, ARIES, backups.',
    'PF',
    [
        ('Two ways to isolate', [
            'Locks: take them all before releasing any (two-phase locking), in practice hold them until commit.',
            'MVCC: an update writes a new version, and each reader sees the one for its snapshot. Readers and writers don\'t block each other.',
        ]),
        ('Beyond the three anomalies', [
            'Lost update: both read, both write, one change is gone. Let the database calculate: SET n = n - 1.',
            'Write skew: both read the same rows, change different ones, and together break a rule. Needs SERIALIZABLE.',
        ]),
        ('Surviving a crash', [
            'Write-ahead log: the log reaches the disk before the commit is confirmed; pages follow later.',
            'A checkpoint writes out dirty pages, so less has to be replayed.',
        ]),
    ],
    [
        ('Serial / serializable', 'One after another · overlapping, but with the same result.'),
        ('Precedence graph', 'A circle means not conflict serializable.'),
        ('Strict 2PL', 'Keeps write locks until commit: no cascading rollbacks.'),
        ('Intention lock', 'A sign on the table: rows inside are locked.'),
        ('Wait-die / wound-wait', 'Deadlock prevention by age; the older transaction wins.'),
        ('Bloat', 'Dead row versions piling up, often due to a long open transaction.'),
        ('Steal, no-force', 'Why recovery needs undo and redo.'),
        ('RPO / RTO', 'How much data may be lost · how long recovery may take.'),
    ],
    [
        card('What is write skew? Give an example.',
             'Two doctors are on call and one must stay. Both check "two on call", and both sign off at once. They change different rows, so there\'s no conflict, yet nobody is left. Snapshot isolation allows it. Prevent it with SERIALIZABLE and a retry, or by locking the rows you checked.'),
        card('What is two-phase locking?',
             'Phase one: only take locks. Phase two: only release them. This guarantees a serializable result. Strict versions hold locks until commit, so nobody reads values that get rolled back. It doesn\'t prevent deadlocks.'),
        card('How does MVCC work, and what does it cost?',
             'An update doesn\'t overwrite; it creates a new version, marked with the transaction that made it. Your snapshot decides which version you see. The cost is old versions: Postgres keeps them in the table until VACUUM, InnoDB in an undo log. Long transactions stop the clean-up.'),
        card('How does a database survive a power failure right after COMMIT?',
             'Before confirming, it writes the change to the write-ahead log and forces that to disk. The table pages may still be old. After a restart, it replays the log from the last checkpoint. Work that was never committed is undone, or in Postgres simply stays invisible.'),
        card('Why write to a log first, instead of straight to the table?',
             'The log is short and only added to at the end, so one quick write makes a commit safe, and several commits can share it. The table pages are spread over the disk and can be written later, in batches.'),
        card('What are the three passes of ARIES recovery?',
             'Analysis: read the log from the last checkpoint to find unfinished transactions and pages that may be old. Redo: repeat all logged changes. Undo: roll back the transactions that never committed. Each page stores the number of its last log entry, so nothing is applied twice.', co='P'),
        card('Someone ran DELETE without WHERE. You have a replica. Are you safe?',
             'No. The replica copied the delete almost at once. You need a backup: restore the last base backup and replay the archived log until just before the mistake (point-in-time recovery). Practise the restore before you need it.', co='FS'),
    ],
    lessons=[('Transactions and ACID', COURSE + 'transactions'), ('Isolation levels', COURSE + 'isolation'), ('Locks and MVCC', COURSE + 'locks-and-mvcc'), ('Surviving a crash', COURSE + 'recovery')],
)

SCALE = topic(
    'dbms-scaling', 'Scaling and choosing', 'DBMS',
    'Replication and lag, partitioning vs sharding, shard keys, CAP and PACELC, two-phase commit, SQL vs NoSQL.',
    'PF',
    [
        ('Order of steps', [
            'Fix queries and indexes, cache, pool connections, buy a bigger machine. Then replicas for reads, and shards last.',
            'Replicas don\'t help with writes: every copy has to do them all.',
        ]),
        ('Choosing', [
            'Ask how the data is connected, how it\'s read, what must never be wrong, and how much there really is.',
            'Start relational unless there\'s a concrete reason not to.',
        ]),
    ],
    [
        ('Sync / async replication', 'Wait for the copy, safe · don\'t wait, fast, may lose the last changes.'),
        ('Split brain', 'Two servers both think they\'re the primary.'),
        ('Partitioning', 'Split a table, usually on one server.'),
        ('Sharding', 'Spread the parts over several servers.'),
        ('Good shard key', 'Many values, even load, in nearly every query.'),
        ('C in CAP vs ACID', 'Everyone sees the latest write · the rules hold.'),
        ('BASE', 'Always an answer; copies agree eventually.'),
        ('NewSQL', 'SQL and transactions over many servers: Spanner, CockroachDB.'),
    ],
    [
        card('A user saves a change and then sees the old value. Why, and how do you fix it?',
             'The read went to a replica that hasn\'t caught up yet (replication lag). Read from the primary for a few seconds after that user writes, or keep the user on one replica. Data that must be fresh, like a balance, should always come from the primary.'),
        card('Partitioning vs sharding?',
             'Partitioning splits a table into parts inside one server, often by month: queries read only the parts they need, and old data is dropped at once. Sharding puts parts on different servers, so writes are spread too. The price is harder joins, transactions and unique constraints.'),
        card('How do you choose a shard key?',
             'It should have many values, spread the load evenly and appear in most queries, so that one shard can answer. customer_id is often good. A country is uneven, and a date sends all new rows to one shard.'),
        card('Explain CAP without saying "pick two of three".',
             'When the network between servers breaks, you must choose: refuse some requests to stay consistent, or answer with possibly old data to stay available. Without a break, you can have both. PACELC adds that even then you trade latency against consistency.'),
        card('What is two-phase commit, and what\'s its weakness?',
             'A coordinator first asks every server to prepare. If all agree, it tells them to commit; otherwise all abort. If the coordinator fails in between, the others are stuck holding locks. Services often use a saga instead.'),
        card('SQL or NoSQL for a new project?',
             'Start with a relational database: transactions, constraints, flexible queries, and JSON columns for varying fields. Choose another for a reason you can name: key-value for sessions and caching, documents for self-contained objects, wide column for huge write loads with known queries, a column store for analytics.',
             fu=('"NoSQL because it scales"?', 'Ask for the numbers first. A single good server handles a lot, and SQL databases can be sharded too.')),
    ],
    lessons=[('More than one machine', COURSE + 'scaling'), ('Choosing a database', COURSE + 'choosing-a-database')],
)

TOPICS = [DESIGN, ENGINE, CONC, SCALE]
