package pubsub.broker;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.Condition;
import java.util.concurrent.locks.ReentrantLock;
import pubsub.model.Message;

/**
 * An append-only log. Reading never removes a message, so each subscriber can be at its own offset.
 * Readers wait on a condition instead of spinning.
 */
public class Topic {
    private final String name;
    private final List<Message> log = new ArrayList<>();
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition newData = lock.newCondition();

    public Topic(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }

    public long append(String key, String payload) {
        lock.lock();
        try {
            long offset = log.size();
            log.add(new Message(offset, key, payload));
            newData.signalAll();
            return offset;
        } finally {
            lock.unlock();
        }
    }

    /** The message at offset, waiting up to `timeoutMillis` for it to exist; null on timeout. */
    public Message read(long offset, long timeoutMillis) throws InterruptedException {
        lock.lock();
        try {
            long nanos = TimeUnit.MILLISECONDS.toNanos(timeoutMillis);
            while (offset >= log.size()) {
                if (nanos <= 0) return null;
                nanos = newData.awaitNanos(nanos);
            }
            return log.get((int) offset);
        } finally {
            lock.unlock();
        }
    }

    public long size() {
        lock.lock();
        try {
            return log.size();
        } finally {
            lock.unlock();
        }
    }
}
