package ratelimiter.limiter;

/** One client's tokens. Refill-and-take is synchronized on the bucket, so clients never wait on each other. */
final class Bucket {
    private final LimitConfig config;
    private double tokens;
    private long lastRefill;

    Bucket(LimitConfig config, long now) {
        this.config = config;
        this.tokens = config.capacity();
        this.lastRefill = now;
    }

    synchronized boolean tryTake(long now) {
        // Lazy refill: no timer thread, just catch up on each call.
        double elapsed = (now - lastRefill) / 1e9;
        tokens = Math.min(config.capacity(), tokens + elapsed * config.refillPerSecond());
        lastRefill = now;
        if (tokens < 1) return false;
        tokens -= 1;
        return true;
    }
}
