package pubsub.broker;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ConcurrentHashMap;

/** Publishers append to topics; each subscription reads at its own pace on its own thread. */
public class Broker {
    private final ConcurrentHashMap<String, Topic> topics = new ConcurrentHashMap<>();
    private final List<Subscription> subscriptions = new ArrayList<>();
    private final List<Thread> threads = new ArrayList<>();

    public long publish(String topic, String key, String payload) {
        return topics.computeIfAbsent(topic, Topic::new).append(key, payload);
    }

    public synchronized Subscription subscribe(String topic, String name, Subscriber s, boolean fromStart) {
        Topic t = topics.computeIfAbsent(topic, Topic::new);
        Subscription sub = new Subscription(name, t, s, fromStart ? 0 : t.size());
        subscriptions.add(sub);
        Thread th = new Thread(sub, "sub-" + name);
        threads.add(th);
        th.start();
        return sub;
    }

    public synchronized void shutdown() throws InterruptedException {
        for (Subscription s : subscriptions) s.stop();
        for (Thread t : threads) t.join();
    }
}
