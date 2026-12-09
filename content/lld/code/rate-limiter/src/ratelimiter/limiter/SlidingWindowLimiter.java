package ratelimiter.limiter;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.concurrent.ConcurrentHashMap;
import ratelimiter.clock.Clock;

/** Sliding window log: at most `limit` requests in any window. Exact, but stores one timestamp per request. */
public class SlidingWindowLimiter implements RateLimiter {
    private final ConcurrentHashMap<String, Deque<Long>> logs = new ConcurrentHashMap<>();
    private final int limit;
    private final long windowNanos;
    private final Clock clock;

    public SlidingWindowLimiter(int limit, long windowMillis, Clock clock) {
        this.limit = limit;
        this.windowNanos = windowMillis * 1_000_000;
        this.clock = clock;
    }

    public boolean allow(String clientId) {
        long now = clock.nanos();
        Deque<Long> log = logs.computeIfAbsent(clientId, id -> new ArrayDeque<>());
        synchronized (log) {
            while (!log.isEmpty() && log.peekFirst() <= now - windowNanos) log.pollFirst();
            if (log.size() >= limit) return false;
            log.addLast(now);
            return true;
        }
    }
}
