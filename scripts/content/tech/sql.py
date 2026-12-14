"""SQL: query writing, window functions and CTEs, indexes and tuning, transactions and locking, design."""
from techlib import card, sf, topic

QUERIES = topic(
    'sql-queries', 'Query writing', 'SQL',
    'Joins, GROUP BY and HAVING, nth highest salary, duplicates, top-N per group, employee vs manager.',
    'S',
    [
        ('Logical order', [
            'FROM / JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT.',
            'So WHERE can\'t use aggregates or SELECT aliases; HAVING filters groups; ORDER BY can use aliases.',
        ]),
        ('Joins', [
            'INNER: matches only. LEFT: every left row, NULLs where no match. FULL: both sides. CROSS: every pair. Self join: a table with itself (employee → manager).',
            'Anti-join ("rows with no match"): LEFT JOIN … WHERE right.id IS NULL, or NOT EXISTS. Beware NOT IN with NULLs.',
        ]),
        ('Patterns to know cold', [
            'Nth highest: DENSE_RANK() = N, or DISTINCT … ORDER BY … LIMIT 1 OFFSET N-1.',
            'Duplicates: GROUP BY cols HAVING COUNT(*) > 1. Delete them: keep MIN(id) or ROW_NUMBER() = 1.',
            'Top-N per group: ROW_NUMBER() OVER (PARTITION BY group ORDER BY value DESC) <= N.',
        ]),
    ],
    [
        ('WHERE vs HAVING', 'Rows before grouping · groups after.'),
        ('COUNT(*) vs COUNT(col)', 'All rows · non-NULL values of col.'),
        ('UNION vs UNION ALL', 'Removes duplicates (sorts) · keeps all (faster).'),
        ('NOT IN trap', 'A NULL in the subquery makes NOT IN return no rows; use NOT EXISTS.'),
        ('EXISTS vs IN', 'EXISTS stops at the first match; both usually optimise to a semi-join.'),
        ('Nth highest', 'DENSE_RANK() OVER (ORDER BY salary DESC) = N.'),
        ('Self join', 'FROM employee e JOIN employee m ON e.manager_id = m.id.'),
        ('GROUP BY rule', 'Every selected column is grouped or aggregated.'),
    ],
    [
        card('Explain the join types.',
             'INNER JOIN: rows that match in both tables. LEFT (OUTER) JOIN: every row from the left, with NULLs for right columns where nothing matches; RIGHT is the mirror. FULL OUTER: all rows from both. CROSS JOIN: every combination. A self join joins a table to itself under two aliases.',
             b=['A condition on the right table in WHERE turns a LEFT JOIN into an INNER one; put it in the ON clause instead.']),
        card('WHERE vs HAVING?',
             'WHERE filters rows before grouping and can\'t use aggregates. HAVING filters groups after GROUP BY and can. Filter rows in WHERE whenever possible: less to group.',
             code='''
             SELECT dept_id, AVG(salary) AS avg_sal
             FROM employee
             WHERE active = true
             GROUP BY dept_id
             HAVING AVG(salary) > 100000;
             ''', lang='sql'),
        card('In what order does SQL evaluate a SELECT?',
             'FROM and JOINs, WHERE, GROUP BY, HAVING, SELECT (expressions and aliases), DISTINCT, ORDER BY, then LIMIT / OFFSET. That is why a SELECT alias can be used in ORDER BY but not in WHERE.'),
        sf('Find the Nth highest salary.',
             'DENSE_RANK handles ties (two people on the top salary are both rank 1). Without window functions, use DISTINCT with OFFSET.',
             code='''
             SELECT DISTINCT salary
             FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
                   FROM employee) t
             WHERE rnk = 3;

             SELECT DISTINCT salary FROM employee
             ORDER BY salary DESC
             LIMIT 1 OFFSET 2;          -- 3rd highest (MySQL, Postgres)
             ''', lang='sql'),
        card('Find the second-highest salary without window functions or LIMIT.',
             'Take the maximum of everything below the maximum. It returns NULL if there is no second salary, which is usually what the question wants.',
             code='''
             SELECT MAX(salary) AS second_highest
             FROM employee
             WHERE salary < (SELECT MAX(salary) FROM employee);
             ''', lang='sql'),
        card('Find duplicate rows (e.g. duplicate emails).',
             'Group by the columns that define a duplicate and keep groups with more than one row.',
             code='''
             SELECT email, COUNT(*) AS n
             FROM users
             GROUP BY email
             HAVING COUNT(*) > 1;
             ''', lang='sql'),
        sf('Delete duplicate rows, keeping one of each.',
             'Number the rows in each duplicate group and delete all but the first; or keep the smallest id per group.',
             code='''
             -- Postgres / SQL Server / MySQL 8 (via a derived table in MySQL)
             DELETE FROM users WHERE id IN (
               SELECT id FROM (
                 SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
                 FROM users) t
               WHERE rn > 1);

             -- MySQL self-join form
             DELETE u1 FROM users u1
             JOIN users u2 ON u1.email = u2.email AND u1.id > u2.id;
             ''', lang='sql',
             fu=('How do you stop it happening again?', 'Add a UNIQUE constraint on the column after cleaning up.')),
        card('Get the top 3 earners in each department.',
             'ROW_NUMBER (or DENSE_RANK to include ties) partitioned by department, then filter in an outer query: window functions can\'t be used in WHERE directly.',
             code='''
             SELECT dept_id, name, salary
             FROM (SELECT e.*, DENSE_RANK() OVER (PARTITION BY dept_id
                                                  ORDER BY salary DESC) AS rnk
                   FROM employee e) t
             WHERE rnk <= 3;
             ''', lang='sql', co='SFP'),
        sf('Find employees who earn more than their manager.',
             'Self join: the employee row to the manager row through manager_id.',
             code='''
             SELECT e.name AS employee
             FROM employee e
             JOIN employee m ON e.manager_id = m.id
             WHERE e.salary > m.salary;
             ''', lang='sql'),
        card('Find departments with no employees (rows with no match).',
             'An anti-join: LEFT JOIN and keep the rows where the right side is NULL, or NOT EXISTS. Avoid NOT IN on a nullable column: one NULL in the subquery makes it return nothing.',
             code='''
             SELECT d.name
             FROM department d
             LEFT JOIN employee e ON e.dept_id = d.id
             WHERE e.id IS NULL;

             SELECT d.name FROM department d
             WHERE NOT EXISTS (SELECT 1 FROM employee e WHERE e.dept_id = d.id);
             ''', lang='sql'),
        card('UNION vs UNION ALL?',
             'UNION removes duplicate rows, which needs a sort or hash step. UNION ALL keeps everything and is faster; use it whenever duplicates are impossible or wanted. Both need the same number of columns with compatible types.'),
        card('COUNT(*) vs COUNT(column) vs COUNT(DISTINCT column)?',
             'COUNT(*) counts rows. COUNT(col) counts rows where col is not NULL. COUNT(DISTINCT col) counts distinct non-NULL values. COUNT(1) is the same as COUNT(*).'),
        card('Subquery vs correlated subquery vs join, and EXISTS vs IN?',
             'A plain subquery runs once and its result is used by the outer query. A correlated subquery refers to the outer row, so logically it runs per row (optimisers often rewrite it as a join). EXISTS returns true at the first matching row; IN compares against a list. Modern optimisers turn both into semi-joins, but NOT IN behaves badly with NULLs.'),
        card('What can you SELECT in a GROUP BY query?',
             'Only the grouped columns, aggregates (COUNT, SUM, AVG, MIN, MAX) and expressions over them. Selecting another column is an error in standard SQL and Postgres (MySQL used to pick an arbitrary value; ONLY_FULL_GROUP_BY now rejects it). If you need the row with the max, use a window function or a join back.'),
    ],
)

WINDOWS = topic(
    'sql-windows', 'Window functions and CTEs', 'SQL',
    'ROW_NUMBER vs RANK vs DENSE_RANK, LAG and LEAD, running totals, CTEs and recursive CTEs.',
    'SP',
    [
        ('Window functions', [
            'Compute across related rows without collapsing them: f() OVER (PARTITION BY … ORDER BY … frame).',
            'Ranking: ROW_NUMBER (1,2,3,4), RANK (1,1,3,4), DENSE_RANK (1,1,2,3).',
            'Offsets: LAG / LEAD look at previous / next rows. Aggregates with ORDER BY give running totals.',
            'Window results can\'t be filtered in WHERE: wrap the query and filter outside.',
        ]),
        ('CTEs', [
            'WITH name AS (…) names a subquery: readable steps, can be referenced more than once.',
            'WITH RECURSIVE walks hierarchies (org charts, categories): an anchor query UNION ALL a step that joins back.',
        ]),
    ],
    [
        ('ROW_NUMBER', 'Unique 1..n, ties broken arbitrarily.'),
        ('RANK', 'Ties share, gaps after (1,1,3).'),
        ('DENSE_RANK', 'Ties share, no gaps (1,1,2).'),
        ('LAG(x, 1)', 'Previous row\'s x in the window order.'),
        ('Running total', 'SUM(x) OVER (ORDER BY d ROWS UNBOUNDED PRECEDING).'),
        ('Default frame', 'With ORDER BY: RANGE UNBOUNDED PRECEDING to CURRENT ROW (ties added together).'),
        ('Recursive CTE', 'Anchor UNION ALL recursive step; stops when the step returns no rows.'),
    ],
    [
        card('What is a window function, and how is it different from GROUP BY?',
             'GROUP BY collapses rows into one per group. A window function computes over a set of related rows (the window: PARTITION BY, ORDER BY, frame) but keeps every row, so you can show each employee next to their department\'s average or rank.',
             code='''
             SELECT name, dept_id, salary,
                    AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg
             FROM employee;
             ''', lang='sql'),
        card('ROW_NUMBER vs RANK vs DENSE_RANK?',
             'For salaries 300, 200, 200, 100: ROW_NUMBER gives 1, 2, 3, 4 (unique, ties broken arbitrarily); RANK gives 1, 2, 2, 4 (ties share, then a gap); DENSE_RANK gives 1, 2, 2, 3 (ties share, no gap). Use DENSE_RANK for "Nth highest value", ROW_NUMBER for "exactly one row per group" and deduplication.'),
        card('Show each month\'s revenue and the change from the previous month.',
             'LAG reads the previous row in the window order (LEAD the next one).',
             code='''
             SELECT month, revenue,
                    revenue - LAG(revenue) OVER (ORDER BY month) AS change
             FROM monthly_revenue;
             ''', lang='sql'),
        card('Write a running total (e.g. an account balance over time).',
             'SUM as a window function ordered by time, partitioned per account. Spell out ROWS: the default frame is RANGE, which adds rows with the same timestamp together.',
             code='''
             SELECT account_id, created_at, amount,
                    SUM(amount) OVER (PARTITION BY account_id
                                      ORDER BY created_at, id
                                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS balance
             FROM ledger_entry;
             ''', lang='sql', co='FS'),
        card('What is a CTE and why use one?',
             'A Common Table Expression (WITH name AS (…)) names a subquery for one statement. It makes multi-step queries readable top to bottom, and a CTE can be referenced several times. Performance is usually the same as a subquery (Postgres 12+ inlines it unless MATERIALIZED).',
             code='''
             WITH dept_avg AS (
               SELECT dept_id, AVG(salary) AS avg_sal FROM employee GROUP BY dept_id
             )
             SELECT e.name, e.salary, d.avg_sal
             FROM employee e JOIN dept_avg d USING (dept_id)
             WHERE e.salary > d.avg_sal;
             ''', lang='sql'),
        card('Use a recursive CTE to list everyone under a manager.',
             'Anchor: the manager. Recursive step: employees whose manager is in the previous result. It stops when a step adds no rows.',
             code='''
             WITH RECURSIVE reports AS (
               SELECT id, name, manager_id, 0 AS depth
               FROM employee WHERE id = 42
               UNION ALL
               SELECT e.id, e.name, e.manager_id, r.depth + 1
               FROM employee e JOIN reports r ON e.manager_id = r.id
             )
             SELECT * FROM reports;
             ''', lang='sql'),
    ],
)

INDEXES = topic(
    'sql-indexes', 'Indexes and tuning', 'SQL',
    'B-trees, clustered vs non-clustered, composite leftmost prefix, covering indexes, when indexes are skipped, EXPLAIN.',
    'PF',
    [
        ('What an index is', [
            'A sorted structure (usually a B+tree) from column values to rows: O(log n) lookups and ordered range scans.',
            'Costs: every INSERT/UPDATE/DELETE maintains it, and it takes space.',
            'Clustered: the table is stored in index order (InnoDB primary key). Non-clustered/secondary: a separate structure pointing to rows.',
        ]),
        ('Using them well', [
            'Composite (a, b, c) serves a, a+b, a+b+c from the left; not b alone. Equality columns first, then the range column.',
            'Covering index: all needed columns are in the index, so no table lookup (index-only scan).',
            'Indexes are skipped for functions on the column, leading-% LIKE, type mismatches, low selectivity, OR across columns.',
        ]),
        ('Tuning loop', [
            'Find slow queries (slow query log, pg_stat_statements) → EXPLAIN (ANALYZE) → fix the plan (index, rewrite, fewer rows) → measure again.',
        ]),
    ],
    [
        ('B+tree', 'Balanced, sorted, leaf pages linked: equality and ranges.'),
        ('Clustered', 'InnoDB PK = table order; secondary indexes store the PK.'),
        ('Postgres', 'Heap table; every index is secondary (CLUSTER is a one-off sort).'),
        ('Leftmost prefix', '(a,b,c) helps WHERE a, a AND b, a AND b AND c.'),
        ('Covering', 'INCLUDE columns or add them to the key → index-only scan.'),
        ('Sargable', 'WHERE created_at >= :d, not WHERE DATE(created_at) = :d.'),
        ('EXPLAIN red flags', 'Full/Seq scan on big tables, huge row estimates, filesort, nested loop over many rows.'),
        ('Selectivity', 'Index the columns that narrow rows down a lot.'),
    ],
    [
        card('What is an index and how does a B-tree index work?',
             'A separate sorted structure that maps column values to rows, so the database can find rows without scanning the table. Most are B+trees: balanced, a few levels deep even for millions of rows, values sorted in the leaves and leaves linked, so equality lookups are O(log n) and range scans and ORDER BY can walk the leaves in order.',
             b=['Every write must update every index on the table, so indexes speed reads and slow writes.']),
        card('Clustered vs non-clustered index?',
             'A clustered index decides how the table itself is stored: rows sit in the leaf pages in key order, so there is only one. In MySQL InnoDB it is the primary key, and secondary indexes store the primary key to find the row (a second lookup). A non-clustered index is a separate structure pointing to rows. Postgres stores tables as heaps, so all its indexes are non-clustered.',
             co='PFS'),
        card('How does a composite index work (the leftmost prefix rule)?',
             'An index on (a, b, c) is sorted by a, then b, then c. It helps queries filtering on a, on a and b, or on a, b and c, and ORDER BY in that order, but not a filter on b or c alone. Put equality columns first and the range column last: (status, created_at) serves WHERE status = ? AND created_at > ?.',
             code='''
             CREATE INDEX idx_orders_cust_status_date ON orders (customer_id, status, created_at);

             -- uses it:   WHERE customer_id = 7 AND status = 'PAID' ORDER BY created_at DESC
             -- uses it:   WHERE customer_id = 7
             -- can't:     WHERE status = 'PAID'
             ''', lang='sql'),
        card('What is a covering index?',
             'An index that contains every column the query needs, so the database answers from the index alone without visiting the table (an "index-only scan", "Using index" in MySQL). Add the extra columns to the key or, in Postgres and SQL Server, as INCLUDE columns.',
             code='''
             CREATE INDEX idx_orders_cust ON orders (customer_id) INCLUDE (total, status);
             SELECT total, status FROM orders WHERE customer_id = 7;  -- index only
             ''', lang='sql'),
        card('When will the database not use an index?',
             'When the condition can\'t be matched against the sorted values: a function or arithmetic on the column (WHERE LOWER(email) = …, DATE(created_at) = …), LIKE \'%abc\' with a leading wildcard, an implicit type conversion (comparing a varchar column to a number), OR across different columns, or a composite index without its leading column. Also when it is cheaper not to: low selectivity (most rows match), small tables, or stale statistics.',
             b=['Fix: rewrite as a range (created_at >= d AND created_at < d + 1), use an expression index, or match types.']),
        card('How do you read an EXPLAIN plan?',
             'It shows how the database will run the query: access method per table (full scan vs index), join order and algorithm, and estimated rows and cost. EXPLAIN ANALYZE (Postgres, MySQL 8) also runs it and shows actual rows and time. Red flags: full or sequential scans on big tables, estimates far from actual rows (stale statistics), "Using filesort / temporary", nested loops over many rows.'),
        card('Which columns should you index, and can you have too many indexes?',
             'Index columns used in selective WHERE filters, JOINs (foreign keys) and ORDER BY / GROUP BY, ideally as one composite index matching the query. Too many indexes slow every write, use memory and space, and confuse the planner; drop unused and duplicate ones (a (a) index is redundant next to (a, b)).'),
        card('A query is slow in production. How do you tune it?',
             'Find it (slow query log, pg_stat_statements, APM). Run EXPLAIN ANALYZE and see where time goes. Then: add or fix an index (composite, covering), make predicates sargable, select only needed columns, paginate with keyset instead of big OFFSETs, fix N+1 at the app layer, update statistics. Measure again; for hot reads consider a cache or a replica.', co='PFS'),
    ],
)

TX = topic(
    'sql-transactions', 'Transactions and locking', 'SQL',
    'ACID, isolation levels and anomalies, optimistic vs pessimistic locking, deadlocks, safe money transfers.',
    'F',
    [
        ('Guarantees', [
            'ACID: Atomic (all or nothing), Consistent (constraints hold), Isolated (concurrent transactions don\'t see each other\'s partial work), Durable (committed survives a crash, via the WAL/redo log).',
            'Anomalies: dirty read, non-repeatable read, phantom read, lost update.',
            'Isolation levels: READ UNCOMMITTED → READ COMMITTED (Postgres, Oracle, SQL Server default) → REPEATABLE READ (MySQL InnoDB default) → SERIALIZABLE.',
        ]),
        ('Locking', [
            'Pessimistic: lock rows up front (SELECT … FOR UPDATE). For high contention and money.',
            'Optimistic: no locks; a version column detects a concurrent change and you retry. For low contention.',
            'Deadlocks: the database detects them and kills one transaction; retry it. Prevent with a consistent lock order and short transactions.',
        ]),
    ],
    [
        ('Dirty read', 'Seeing uncommitted data. Prevented from READ COMMITTED.'),
        ('Non-repeatable read', 'Same row, different value on re-read. Prevented from REPEATABLE READ.'),
        ('Phantom', 'Re-run query returns new rows. Prevented by SERIALIZABLE (InnoDB RR mostly too).'),
        ('Lost update', 'Two read-modify-writes overwrite each other.'),
        ('FOR UPDATE', 'Exclusive row lock until commit.'),
        ('SKIP LOCKED', 'Skip rows others locked: job queues.'),
        ('NOWAIT', 'Fail at once instead of waiting.'),
        ('Optimistic', 'UPDATE … WHERE id = ? AND version = ?; 0 rows → retry.'),
        ('Deadlock fix', 'Same lock order, short transactions, retry on deadlock error.'),
    ],
    [
        card('What does ACID mean?',
             'Atomicity: all statements commit or none do. Consistency: the transaction moves the database from one valid state to another (constraints, foreign keys). Isolation: concurrent transactions behave as if run in some order, to the degree the isolation level promises. Durability: once committed it survives crashes, because it was written to the write-ahead (redo) log first.', co='FS'),
        card('What are dirty reads, non-repeatable reads and phantom reads?',
             'Dirty read: you read another transaction\'s uncommitted change, which may roll back. Non-repeatable read: you read a row twice and get different values because someone committed an update in between. Phantom read: you re-run a range query and new rows appear because someone inserted them. Plus the lost update: two transactions read, modify and write the same row and one overwrites the other.', co='FS'),
        card('What are the isolation levels and their defaults?',
             'READ UNCOMMITTED allows dirty reads. READ COMMITTED prevents dirty reads (default in Postgres, Oracle and SQL Server). REPEATABLE READ also prevents non-repeatable reads (default in MySQL InnoDB, which also blocks most phantoms with gap locks). SERIALIZABLE prevents all anomalies, at the cost of more locking or aborted transactions you must retry.',
             fu=('How do you set it in Spring?', '@Transactional(isolation = Isolation.REPEATABLE_READ); the default uses the database\'s level.')),
        card('Optimistic vs pessimistic locking?',
             'Pessimistic: lock the rows when you read them (SELECT … FOR UPDATE) so others wait; safe under heavy contention, but holds locks and risks deadlocks. Optimistic: don\'t lock; keep a version column and update with WHERE version = ?; zero updated rows means someone else won, so retry or report a conflict. Best when conflicts are rare.',
             code='''
             -- pessimistic
             SELECT balance FROM account WHERE id = 1 FOR UPDATE;

             -- optimistic
             UPDATE account SET balance = 900, version = version + 1
             WHERE id = 1 AND version = 7;      -- 0 rows → conflict
             ''', lang='sql'),
        card('How do database deadlocks happen and how do you handle them?',
             'Transaction A locks row 1 then wants row 2; B locks row 2 then wants row 1. The database detects the cycle and aborts one with a deadlock error. Handle it by retrying that transaction; prevent it by locking rows in a consistent order (e.g. by id), keeping transactions short, and indexing so updates lock fewer rows.'),
        card('How do you transfer money between accounts safely?',
             'One transaction; lock both rows in a fixed order (smaller id first) or use a conditional update; check the balance in the same statement; and record a ledger entry. An idempotency key stops a retried request from transferring twice.',
             code='''
             BEGIN;
             SELECT id FROM account WHERE id IN (:from, :to) ORDER BY id FOR UPDATE;
             UPDATE account SET balance = balance - :amt
               WHERE id = :from AND balance >= :amt;   -- 0 rows → insufficient funds, ROLLBACK
             UPDATE account SET balance = balance + :amt WHERE id = :to;
             INSERT INTO ledger (from_id, to_id, amount, idempotency_key) VALUES (...);
             COMMIT;
             ''', lang='sql'),
        card('Shared vs exclusive locks, row vs table locks?',
             'A shared (read) lock lets others read but not write; an exclusive (write) lock blocks other locks. Row locks lock only the rows touched and allow high concurrency (InnoDB, Postgres); table locks lock everything (some DDL, LOCK TABLE). An UPDATE without a usable index may lock many more rows than intended.'),
        card('What are SELECT … FOR UPDATE SKIP LOCKED and NOWAIT for?',
             'SKIP LOCKED returns only rows nobody else has locked, so several workers can each grab different jobs from one table queue without blocking. NOWAIT fails immediately instead of waiting for a lock (e.g. "seat already being booked").',
             code='''
             SELECT id FROM jobs
             WHERE status = 'PENDING'
             ORDER BY created_at
             LIMIT 10
             FOR UPDATE SKIP LOCKED;
             ''', lang='sql', co='FP'),
    ],
)

DESIGN = topic(
    'sql-design', 'Schema design basics', 'SQL',
    'Normalization 1NF–3NF, when to denormalize, DELETE vs TRUNCATE vs DROP.',
    'S',
    [
        ('Normal forms', [
            '1NF: atomic values, no repeating groups. 2NF: no column depends on part of a composite key. 3NF: no column depends on another non-key column.',
            'Normalize to avoid update anomalies; denormalize deliberately for read speed.',
        ]),
        ('Removing data', [
            'DELETE: row by row, WHERE allowed, triggers fire, can roll back.',
            'TRUNCATE: empties the table fast, resets identity, no WHERE.',
            'DROP: removes the table and its definition.',
        ]),
    ],
    [
        ('1NF', 'One value per cell; no lists or repeating columns.'),
        ('2NF', '1NF + every non-key column depends on the whole key.'),
        ('3NF', '2NF + no transitive dependencies (non-key → non-key).'),
        ('Denormalize', 'Copies or aggregates for read-heavy paths; keep them in sync.'),
        ('DELETE / TRUNCATE / DROP', 'Rows (DML) · all rows (DDL) · the table itself.'),
    ],
    [
        card('Explain 1NF, 2NF and 3NF.',
             '1NF: each column holds one atomic value and there are no repeating groups (no "phones" column with a list). 2NF: 1NF and every non-key column depends on the whole primary key, not part of a composite one. 3NF: 2NF and no non-key column depends on another non-key column (store dept_id, not dept_id and dept_name). The point is to store each fact once, so updates can\'t leave copies disagreeing.'),
        card('When would you denormalize?',
             'When a read path is hot and joins or aggregations are too slow: storing an order\'s total, a post\'s comment count, or a customer name on an invoice (which should not change later anyway). The price is keeping copies in sync (in the same transaction, triggers or events) and more storage. Measure first; an index often solves it.', co='SP'),
        card('DELETE vs TRUNCATE vs DROP?',
             'DELETE removes rows one by one (DML): it takes a WHERE, fires triggers, is logged per row and can be rolled back. TRUNCATE removes all rows at once (DDL): much faster, resets identity counters, no WHERE, no row triggers, and fails if foreign keys reference the table; in MySQL it can\'t be rolled back (Postgres can). DROP removes the table itself, with its indexes and data.'),
    ],
)

TOPICS = [QUERIES, WINDOWS, INDEXES, TX, DESIGN]
