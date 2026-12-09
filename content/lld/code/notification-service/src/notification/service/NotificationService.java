package notification.service;

import java.util.List;
import java.util.Set;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import notification.channel.ChannelFactory;
import notification.channel.SendException;
import notification.model.ChannelType;
import notification.model.Message;
import notification.model.Notification;
import notification.model.Priority;

/**
 * send() dedupes and queues, then returns (producer-consumer). Workers always drain HIGH before LOW,
 * retry with exponential backoff, and give up into a dead-letter list.
 */
public class NotificationService {
    private static final int MAX_TRIES = 4;
    private final BlockingQueue<Notification> high = new LinkedBlockingQueue<>();
    private final BlockingQueue<Notification> low = new LinkedBlockingQueue<>();
    private final Set<String> seenKeys = ConcurrentHashMap.newKeySet();
    private final List<String> deadLetters = new CopyOnWriteArrayList<>();
    private final List<String> log = new CopyOnWriteArrayList<>();
    private final AtomicInteger inFlight = new AtomicInteger();
    private final ChannelFactory channels;
    private final PreferenceStore prefs;
    private final Templates templates;
    private final ExecutorService workers;
    private final long baseBackoffMillis;
    private final int workerCount;
    private volatile boolean running = true;

    public NotificationService(ChannelFactory channels, PreferenceStore prefs, Templates templates, int workerCount, long baseBackoffMillis) {
        this.channels = channels;
        this.prefs = prefs;
        this.templates = templates;
        this.baseBackoffMillis = baseBackoffMillis;
        this.workerCount = workerCount;
        this.workers = Executors.newFixedThreadPool(workerCount);
    }

    public void start() {
        for (int i = 0; i < workerCount; i++) workers.submit(this::workLoop);
    }

    /** Returns false for a duplicate (same idempotency key). */
    public boolean send(Notification n) {
        if (!seenKeys.add(n.idempotencyKey())) return false;
        inFlight.incrementAndGet();
        (n.priority() == Priority.HIGH ? high : low).add(n);
        return true;
    }

    private void workLoop() {
        while (running) {
            try {
                Notification n = high.poll();
                if (n == null) n = low.poll(20, TimeUnit.MILLISECONDS);
                if (n == null) continue;
                deliver(n);
                inFlight.decrementAndGet();
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private void deliver(Notification n) throws InterruptedException {
        String body = templates.render(n.template(), n.data());
        for (ChannelType type : prefs.channels(n.userId(), n.template())) {
            Message m = new Message(prefs.address(n.userId(), type), body);
            for (int attempt = 1; ; attempt++) {
                try {
                    channels.of(type).send(m);
                    log.add(n.priority() + " " + type + " → " + m.to() + (attempt > 1 ? " (try " + attempt + ")" : ""));
                    break;
                } catch (SendException e) {
                    if (attempt == MAX_TRIES) {
                        deadLetters.add(n.idempotencyKey() + " via " + type + ": " + e.getMessage());
                        break;
                    }
                    long backoff = baseBackoffMillis * (1L << (attempt - 1));
                    Thread.sleep(backoff + (long) (Math.random() * baseBackoffMillis)); // jitter
                }
            }
        }
    }

    /** Waits for the queues to empty, then stops the workers. */
    public void shutdown() throws InterruptedException {
        while (inFlight.get() > 0) Thread.sleep(10);
        running = false;
        workers.shutdown();
        workers.awaitTermination(5, TimeUnit.SECONDS);
    }

    public List<String> log() {
        return log;
    }

    public List<String> deadLetters() {
        return deadLetters;
    }
}
