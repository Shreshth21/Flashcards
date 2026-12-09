package scheduler;

import java.util.concurrent.atomic.AtomicInteger;
import scheduler.core.Scheduler;
import scheduler.trigger.FixedDelay;
import scheduler.trigger.FixedRate;
import scheduler.trigger.OneOff;

/** Demo: one-off, fixed rate and fixed delay tasks, a slow task that doesn't block others, a retry, a cancel. */
public class Main {
    public static void main(String[] args) throws Exception {
        Scheduler s = new Scheduler(3);
        s.schedule("report", () -> { }, new OneOff(150));
        s.schedule("heartbeat", () -> { }, new FixedRate(50, 4));
        s.schedule("slow-export", () -> Thread.sleep(120), new FixedDelay(40, 2));
        AtomicInteger calls = new AtomicInteger();
        s.schedule("flaky-sync", () -> {
            if (calls.incrementAndGet() < 3) throw new IllegalStateException("network blip");
        }, new OneOff(30));
        s.schedule("cancel-me", () -> System.out.println("should not run"), new OneOff(100));
        s.cancel("cancel-me");

        Thread.sleep(500);
        s.shutdown();
        s.log().forEach(System.out::println);
    }
}
