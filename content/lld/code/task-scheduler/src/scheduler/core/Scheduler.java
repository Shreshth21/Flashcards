package scheduler.core;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.OptionalLong;
import java.util.PriorityQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.Condition;
import java.util.concurrent.locks.ReentrantLock;
import scheduler.task.Task;
import scheduler.trigger.Trigger;

/**
 * A min-heap by next run time; one dispatcher thread waits for the earliest task (no polling) and hands it to
 * a worker pool, so a slow task never delays the others. Cancel is lazy: the dispatcher skips cancelled tasks.
 */
public final class Scheduler {
    private static final int MAX_ATTEMPTS = 3;
    private final PriorityQueue<ScheduledTask> heap = new PriorityQueue<>(Comparator.comparingLong((ScheduledTask t) -> t.nextRun));
    private final Map<String, ScheduledTask> byId = new ConcurrentHashMap<>();
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition changed = lock.newCondition();
    private final ExecutorService workers;
    private final Thread dispatcher;
    private final long start = System.currentTimeMillis();
    private final List<String> log = new CopyOnWriteArrayList<>();
    private volatile boolean running = true;

    public Scheduler(int workerCount) {
        workers = Executors.newFixedThreadPool(workerCount);
        dispatcher = new Thread(this::dispatchLoop, "dispatcher");
        dispatcher.start();
    }

    public long now() {
        return System.currentTimeMillis() - start;
    }

    public ScheduledTask schedule(String id, Task task, Trigger trigger) {
        OptionalLong first = trigger.first(now());
        ScheduledTask st = new ScheduledTask(id, task, trigger, first.orElseThrow());
        byId.put(id, st);
        enqueue(st);
        return st;
    }

    public boolean cancel(String id) {
        ScheduledTask st = byId.get(id);
        if (st == null || st.state == TaskState.DONE) return false;
        st.state = TaskState.CANCELLED;
        return true;
    }

    private void enqueue(ScheduledTask st) {
        lock.lock();
        try {
            heap.add(st);
            changed.signal(); // it may be earlier than what the dispatcher is waiting for
        } finally {
            lock.unlock();
        }
    }

    private void dispatchLoop() {
        while (running) {
            ScheduledTask due;
            lock.lock();
            try {
                while (running && (heap.isEmpty() || heap.peek().nextRun > now())) {
                    long wait = heap.isEmpty() ? 100 : heap.peek().nextRun - now();
                    changed.await(Math.max(wait, 1), TimeUnit.MILLISECONDS);
                }
                if (!running) return;
                due = heap.poll();
            } catch (InterruptedException e) {
                return;
            } finally {
                lock.unlock();
            }
            if (due.state == TaskState.CANCELLED) continue;
            due.state = TaskState.RUNNING;
            workers.submit(() -> runOnce(due));
        }
    }

    private void runOnce(ScheduledTask st) {
        long planned = st.nextRun;
        try {
            st.task.run();
            st.attempts = 0;
            log.add(String.format("%4d ms  %s ran (planned %d ms)", now(), st.id, planned));
            OptionalLong next = st.trigger.next(planned, now());
            if (next.isPresent() && st.state != TaskState.CANCELLED) {
                st.nextRun = next.getAsLong();
                st.state = TaskState.SCHEDULED;
                enqueue(st);
            } else if (st.state != TaskState.CANCELLED) {
                st.state = TaskState.DONE;
            }
        } catch (Exception e) {
            if (++st.attempts >= MAX_ATTEMPTS) {
                st.state = TaskState.FAILED;
                log.add(String.format("%4d ms  %s FAILED after %d tries: %s", now(), st.id, st.attempts, e.getMessage()));
            } else {
                st.nextRun = now() + 20L * (1L << st.attempts); // backoff
                st.state = TaskState.SCHEDULED;
                log.add(String.format("%4d ms  %s failed (%s), retry %d", now(), st.id, e.getMessage(), st.attempts));
                enqueue(st);
            }
        }
    }

    public void shutdown() throws InterruptedException {
        running = false;
        lock.lock();
        try {
            changed.signalAll();
        } finally {
            lock.unlock();
        }
        dispatcher.join();
        workers.shutdown();
        workers.awaitTermination(5, TimeUnit.SECONDS);
    }

    public List<String> log() {
        return log;
    }
}
