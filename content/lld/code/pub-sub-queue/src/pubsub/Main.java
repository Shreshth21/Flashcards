package pubsub;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import pubsub.broker.Broker;
import pubsub.broker.Subscription;

/** Demo: a fast and a slow subscriber, a handler that fails once (redelivered), and a replay. */
public class Main {
    public static void main(String[] args) throws Exception {
        Broker broker = new Broker();
        List<String> billing = new CopyOnWriteArrayList<>();
        List<String> analytics = new CopyOnWriteArrayList<>();
        AtomicBoolean failOnce = new AtomicBoolean(true);

        Subscription bill = broker.subscribe("orders", "billing", m -> {
            if (m.offset() == 2 && failOnce.getAndSet(false)) throw new IllegalStateException("db blip");
            billing.add(m.payload());
        }, true);
        Subscription slow = broker.subscribe("orders", "analytics", m -> {
            Thread.sleep(15);
            analytics.add(m.payload());
        }, true);

        for (int i = 1; i <= 6; i++) broker.publish("orders", "order-" + i, "order " + i + " placed");
        Thread.sleep(60);
        System.out.println("After 60 ms: billing at offset " + bill.offset() + ", analytics at " + slow.offset() + " (slow, but not blocking billing)");
        Thread.sleep(200);
        System.out.println("Billing got (order 3 failed once and was redelivered): " + billing);
        System.out.println("Analytics got: " + analytics.size() + " messages");

        bill.seek(4);
        Thread.sleep(80);
        System.out.println("Billing replayed from offset 4: " + billing.subList(6, billing.size()));
        broker.shutdown();
    }
}
