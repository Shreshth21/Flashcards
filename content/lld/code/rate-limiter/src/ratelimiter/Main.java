package ratelimiter;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import ratelimiter.clock.FakeClock;
import ratelimiter.limiter.LimitConfig;
import ratelimiter.limiter.RateLimiter;
import ratelimiter.limiter.SlidingWindowLimiter;
import ratelimiter.limiter.TokenBucketLimiter;

/** Demo: a burst, refill over (fake) time, plans per client, and many threads on one bucket. */
public class Main {
    public static void main(String[] args) throws InterruptedException {
        FakeClock clock = new FakeClock();
        RateLimiter tb = new TokenBucketLimiter(id -> id.startsWith("pro-") ? new LimitConfig(10, 10) : new LimitConfig(3, 1), clock);

        System.out.println("Free client bursts 5 requests (capacity 3, 1/s):");
        for (int i = 1; i <= 5; i++) System.out.println("  request " + i + ": " + (tb.allow("free-ana") ? "allowed" : "429"));
        clock.advanceMillis(1_000);
        System.out.println("  after 1 s: " + (tb.allow("free-ana") ? "allowed" : "429") + " (one token refilled)");

        int pro = 0;
        for (int i = 0; i < 12; i++) if (tb.allow("pro-ben")) pro++;
        System.out.println("Pro client, 12 at once: " + pro + " allowed (capacity 10)");

        RateLimiter sw = new SlidingWindowLimiter(2, 1_000, clock);
        System.out.print("Sliding window, 2 per second:");
        for (int i = 0; i < 3; i++) System.out.print(" " + sw.allow("che"));
        clock.advanceMillis(1_001);
        System.out.println(" | after 1 s: " + sw.allow("che"));

        RateLimiter shared = new TokenBucketLimiter(id -> new LimitConfig(100, 0.0001), clock);
        AtomicInteger ok = new AtomicInteger();
        ExecutorService pool = Executors.newFixedThreadPool(8);
        for (int i = 0; i < 1_000; i++) pool.submit(() -> {
            if (shared.allow("dev")) ok.incrementAndGet();
        });
        pool.shutdown();
        pool.awaitTermination(10, TimeUnit.SECONDS);
        System.out.println("8 threads, 1,000 requests at a capacity-100 bucket: exactly " + ok.get() + " allowed");
    }
}
