package logframework.appender;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import logframework.core.LogLevel;
import logframework.core.LogMessage;

/**
 * Producer-consumer: callers drop messages on a bounded queue and return; one worker writes them.
 * When the queue is full, DEBUG/INFO are dropped but WARN/ERROR wait, so errors are never lost.
 */
public class AsyncAppender implements Appender {
    private final Appender target;
    private final BlockingQueue<LogMessage> queue;
    private final Thread worker;
    private final AtomicLong dropped = new AtomicLong();
    private volatile boolean running = true;

    public AsyncAppender(Appender target, int capacity) {
        this.target = target;
        this.queue = new ArrayBlockingQueue<>(capacity);
        this.worker = new Thread(this::drain, "log-writer");
        worker.setDaemon(true);
        worker.start();
    }

    public void append(LogMessage m) {
        if (m.level().atLeast(LogLevel.WARN)) {
            try {
                queue.put(m);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        } else if (!queue.offer(m)) {
            dropped.incrementAndGet();
        }
    }

    private void drain() {
        try {
            while (running || !queue.isEmpty()) {
                LogMessage m = queue.poll(50, TimeUnit.MILLISECONDS);
                if (m != null) target.append(m);
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public long dropped() {
        return dropped.get();
    }

    /** Drain what's queued, then stop. */
    public void shutdown() throws InterruptedException {
        running = false;
        worker.join();
    }
}
