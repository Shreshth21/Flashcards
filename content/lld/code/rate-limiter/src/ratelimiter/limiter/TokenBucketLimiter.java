package ratelimiter.limiter;

import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import ratelimiter.clock.Clock;

/** Allows bursts up to capacity, then a steady rate. One bucket per client. */
public class TokenBucketLimiter implements RateLimiter {
    private final ConcurrentHashMap<String, Bucket> buckets = new ConcurrentHashMap<>();
    private final Function<String, LimitConfig> configFor;
    private final Clock clock;

    public TokenBucketLimiter(Function<String, LimitConfig> configFor, Clock clock) {
        this.configFor = configFor;
        this.clock = clock;
    }

    public boolean allow(String clientId) {
        long now = clock.nanos();
        return buckets.computeIfAbsent(clientId, id -> new Bucket(configFor.apply(id), now)).tryTake(now);
    }
}
