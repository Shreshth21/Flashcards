"""Java: concurrency."""
from techlib import card, topic

CONCURRENCY = topic(
    'java-concurrency', 'Concurrency', 'Java',
    'volatile and the JMM, locks, executors, CompletableFuture, producer-consumer, deadlock, CAS.',
    'F',
    [
        ('Memory model', [
            'Without synchronization a thread may never see another thread\'s write (caches, reordering).',
            'happens-before: unlock → later lock of the same monitor, volatile write → later read, thread start/join.',
            'volatile = visibility and ordering, not atomicity: count++ on a volatile still races.',
        ]),
        ('Locks', [
            'synchronized: reentrant monitor, released automatically, one wait set.',
            'ReentrantLock: tryLock, timeouts, interruptible waits, fairness, many Conditions; unlock in finally.',
            'Atomic* classes use CAS (compare-and-set) loops: lock-free counters and flags.',
        ]),
        ('Executors and futures', [
            'Prefer an ExecutorService over new Thread(): pooled threads, bounded queues, clean shutdown.',
            'ThreadPoolExecutor: core threads → queue → extra threads up to max → rejection policy.',
            'Callable returns a value via Future (get blocks); CompletableFuture chains async steps without blocking.',
        ]),
        ('Coordination', [
            'BlockingQueue solves producer-consumer: put blocks when full, take blocks when empty.',
            'CountDownLatch (wait for N events, one-shot), CyclicBarrier (N threads meet, reusable), Semaphore (N permits).',
            'Deadlock needs mutual exclusion, hold-and-wait, no preemption and a circular wait; break it with a global lock order or tryLock with timeout.',
            'ThreadLocal gives each thread its own value; always remove() in pooled threads.',
        ]),
    ],
    [
        ('volatile', 'Visibility + no reordering; not atomic.'),
        ('synchronized', 'Mutual exclusion + visibility; static methods lock the Class object.'),
        ('ReentrantLock', 'lock() then try { … } finally { unlock(); }; tryLock, fair, Conditions.'),
        ('wait vs sleep', 'wait releases the monitor (call in a while loop); sleep keeps it.'),
        ('Pool flow', 'core → queue → max → RejectedExecutionHandler.'),
        ('Future.get()', 'Blocks; use a timeout. CompletableFuture.join() throws unchecked.'),
        ('thenApply / thenCompose', 'map a value · flatMap a future.'),
        ('CAS', 'Compare-and-set in a retry loop; ABA fixed with AtomicStampedReference.'),
        ('Latch / barrier / semaphore', 'Wait for N · N meet, reusable · N permits.'),
        ('ThreadLocal', 'Per-thread value; remove() in finally on pools.'),
        ('Thread states', 'NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING, TERMINATED.'),
    ],
    [
        card('What are the ways to create and run a thread?',
             'Extend Thread, pass a Runnable to a Thread, or (the usual answer) submit a Runnable or Callable to an ExecutorService. Since Java 21 there are also virtual threads (Thread.ofVirtual(), Executors.newVirtualThreadPerTaskExecutor()).',
             b=['start() runs run() on a new thread; calling run() directly just runs it on the current thread.'], co='FS'),
        card('What does volatile guarantee, and what does it not?',
             'A volatile write is visible to every later read of that variable, and reads and writes around it are not reordered across it (a happens-before edge). It does not make compound actions atomic: count++ is read, add, write, and two threads can lose an update.',
             b=['Good for a stop flag or publishing an immutable object; use AtomicInteger or a lock for counters.'], co='FS'),
        card('What is the Java Memory Model\'s happens-before?',
             'A rule for when one thread\'s writes are guaranteed visible to another. Main edges: unlocking a monitor happens-before later locking it; a volatile write happens-before later reads of it; Thread.start() happens-before the thread\'s actions; a thread\'s actions happen-before another thread\'s join() on it returns. Without such an edge, the JIT and CPU caches may hide or reorder writes.'),
        card('How does synchronized work?',
             'Every object has a monitor. A synchronized method or block acquires it (reentrant: the same thread can take it again), so only one thread runs the code at a time, and it gives visibility on exit and entry. Instance methods lock this, static methods lock the Class object, a block locks the object you name.', co='FS'),
        card('synchronized vs ReentrantLock?',
             'Both are reentrant mutual-exclusion locks with the same visibility guarantees. ReentrantLock adds tryLock (with timeout), lockInterruptibly, optional fairness and several Condition queues, but you must unlock in finally. Use synchronized by default; ReentrantLock when you need those features.',
             code='''
             lock.lock();
             try {
                 balance -= amount;
             } finally {
                 lock.unlock();
             }
             '''),
        card('wait/notify vs sleep?',
             'wait() must be called while holding the object\'s monitor; it releases the monitor and sleeps until notify/notifyAll (or a spurious wakeup), so always wait in a while loop that re-checks the condition. sleep() pauses the thread and keeps any locks it holds.'),
        card('Why use an ExecutorService, and which pool should you pick?',
             'It reuses threads, bounds concurrency, queues work and shuts down cleanly. In production build a ThreadPoolExecutor with a bounded queue and a rejection policy: Executors.newFixedThreadPool uses an unbounded queue (can run out of memory) and newCachedThreadPool can create unbounded threads.',
             b=['CPU-bound work: about one thread per core. Blocking I/O: more threads, or virtual threads (Java 21).', 'Always shutdown() then awaitTermination().']),
        card('How does ThreadPoolExecutor decide what to do with a new task?',
             'Fewer than core threads running: start a new thread. Otherwise queue it. Queue full: start threads up to max. At max with a full queue: reject (default AbortPolicy throws; CallerRunsPolicy runs it on the caller, which slows producers down).',
             code='''
             new ThreadPoolExecutor(8, 16, 60, TimeUnit.SECONDS,
                     new ArrayBlockingQueue<>(1_000),
                     new ThreadPoolExecutor.CallerRunsPolicy());
             '''),
        card('Runnable vs Callable, and what is a Future?',
             'Runnable.run() returns nothing and can\'t throw checked exceptions; Callable.call() returns a value and can. submit() returns a Future: get() blocks until the result is ready (use the timeout version), cancel() tries to interrupt, and an exception in the task comes back wrapped in ExecutionException.', co='FS'),
        card('What is CompletableFuture and how do you chain it?',
             'A Future you can compose without blocking: start async work, transform results, combine futures and handle errors in a pipeline. Pass your own executor; the default is the common ForkJoinPool, a bad place for blocking I/O.',
             code='''
             CompletableFuture<User> user = supplyAsync(() -> users.find(id), pool);
             CompletableFuture<List<Order>> orders = supplyAsync(() -> orderApi.list(id), pool);

             user.thenCombine(orders, Profile::new)
                 .orTimeout(2, TimeUnit.SECONDS)
                 .exceptionally(ex -> Profile.empty())
                 .thenAccept(this::render);
             ''', v='Java 8'),
        card('thenApply vs thenCompose (and thenCombine)?',
             'thenApply maps the result with a plain function (like map). thenCompose takes a function that returns another CompletableFuture and flattens it (like flatMap), so async calls run in sequence without nesting. thenCombine waits for two independent futures and merges their results.', v='Java 8'),
        card('Write producer-consumer with a BlockingQueue.',
             'The queue does the waiting: put blocks while full, take blocks while empty. No wait/notify needed.',
             code='''
             BlockingQueue<Integer> q = new ArrayBlockingQueue<>(10);

             Thread producer = new Thread(() -> {
                 try {
                     for (int i = 0; i < 100; i++) q.put(i);
                     q.put(-1);                       // poison pill: tells the consumer to stop
                 } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
             });
             Thread consumer = new Thread(() -> {
                 try {
                     for (int x; (x = q.take()) != -1; ) System.out.println(x);
                 } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
             });
             producer.start(); consumer.start();
             ''', co='FS'),
        card('Print even and odd numbers alternately with two threads.',
             'Share one lock and a counter; each thread waits (in a while loop) until it is its turn, prints, increments and notifies the other.',
             code='''
             class EvenOdd {
                 private int n = 1;
                 private final int max = 10;

                 synchronized void print(boolean odd) throws InterruptedException {
                     while (n <= max) {
                         while (n <= max && (n % 2 == 1) != odd) wait();
                         if (n <= max) System.out.println(Thread.currentThread().getName() + " " + n++);
                         notifyAll();
                     }
                 }
             }
             var p = new EvenOdd();
             new Thread(() -> { try { p.print(true); } catch (InterruptedException ignored) {} }, "odd").start();
             new Thread(() -> { try { p.print(false); } catch (InterruptedException ignored) {} }, "even").start();
             ''', co='FS'),
        card('What causes a deadlock and how do you prevent it?',
             'Two or more threads each hold a lock the other needs. It needs all four: mutual exclusion, hold-and-wait, no preemption and a circular wait. Prevent it by always taking locks in one global order (e.g. by account id), using tryLock with a timeout and backing off, and keeping lock scopes small.',
             b=['Find it with a thread dump (jstack or jcmd Thread.print): the JVM reports "Found one Java-level deadlock".'],
             fu=('How do you lock two accounts for a transfer without deadlock?', 'Lock the account with the smaller id first, then the other, whichever direction the money moves.')),
        card('What is ThreadLocal and what is the trap with thread pools?',
             'A variable with a separate value per thread: request context, a user id for logging (MDC), a non-thread-safe formatter. Pool threads live forever, so a value left behind leaks memory and bleeds into the next request; set it and remove() it in finally.'),
        card('How do Atomic classes work (CAS), and what is the ABA problem?',
             'AtomicInteger and friends use a CPU compare-and-set: read the value, compute the new one, and swap only if it is still the old value; otherwise retry. No locks, so no blocking. ABA: the value changes A → B → A between your read and CAS, so the CAS wrongly succeeds; AtomicStampedReference adds a version to catch it.',
             b=['Under heavy contention LongAdder beats AtomicLong for counters.']),
        card('CountDownLatch vs CyclicBarrier vs Semaphore?',
             'CountDownLatch: one or more threads wait until a count reaches zero (e.g. wait for N services to start); one-shot. CyclicBarrier: N threads wait for each other at a point, then all continue; reusable. Semaphore: N permits limit how many threads use a resource at once (e.g. 10 DB calls).', co='FS'),
        card('What are the thread states?',
             'NEW (created), RUNNABLE (running or ready), BLOCKED (waiting for a monitor), WAITING (wait/join/park with no timeout), TIMED_WAITING (sleep or a timed wait), TERMINATED.', co='FS'),
        card('Write a thread-safe lazy singleton.',
             'Double-checked locking needs volatile, or another thread can see a half-constructed object. The holder idiom (or an enum) is simpler and lazy for free.',
             code='''
             class Config {
                 private static volatile Config instance;
                 static Config get() {
                     if (instance == null) {
                         synchronized (Config.class) {
                             if (instance == null) instance = new Config();
                         }
                     }
                     return instance;
                 }
             }
             // Simpler: class Holder { static final Config INSTANCE = new Config(); }
             ''', co='FS'),
        card('Is "if (!map.containsKey(k)) map.put(k, v)" safe on a ConcurrentHashMap?',
             'No: each call is thread-safe but the check-then-act pair isn\'t, so two threads can both put. Use the atomic methods: putIfAbsent, computeIfAbsent, compute or merge.',
             code='''
             counts.merge(word, 1, Integer::sum);
             cache.computeIfAbsent(key, k -> load(k));
             ''', v='Java 8'),
    ],
)

TOPICS = [CONCURRENCY]
