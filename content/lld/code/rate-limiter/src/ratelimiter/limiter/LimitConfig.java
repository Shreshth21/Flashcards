package ratelimiter.limiter;

/** capacity = burst size; refillPerSecond = steady rate. */
public record LimitConfig(int capacity, double refillPerSecond) {
}
