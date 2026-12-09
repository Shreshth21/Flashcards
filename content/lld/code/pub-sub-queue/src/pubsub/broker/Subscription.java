package pubsub.broker;

import java.util.concurrent.atomic.AtomicLong;

/** One subscriber on one topic, with its own offset and thread. Advancing after success = at least once. */
public class Subscription implements Runnable {
    private final String name;
    private final Topic topic;
    private final Subscriber subscriber;
    private final AtomicLong offset;
    private volatile boolean running = true;

    Subscription(String name, Topic topic, Subscriber subscriber, long startOffset) {
        this.name = name;
        this.topic = topic;
        this.subscriber = subscriber;
        this.offset = new AtomicLong(startOffset);
    }

    public void run() {
        try {
            while (running) {
                var m = topic.read(offset.get(), 50);
                if (m == null) continue;
                try {
                    subscriber.onMessage(m);
                    offset.incrementAndGet();
                } catch (InterruptedException e) {
                    throw e;
                } catch (Exception e) {
                    Thread.sleep(10); // retry the same message
                }
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    /** Replay from an earlier point: the messages are still in the log. */
    public void seek(long to) {
        offset.set(to);
    }

    public long offset() {
        return offset.get();
    }

    public String name() {
        return name;
    }

    void stop() {
        running = false;
    }
}
