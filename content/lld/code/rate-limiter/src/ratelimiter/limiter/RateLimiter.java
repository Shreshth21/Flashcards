package ratelimiter.limiter;

/** One interface, several algorithms (Strategy). */
public interface RateLimiter {
    boolean allow(String clientId);
}
