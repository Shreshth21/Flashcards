package ratelimiter.clock;

public class SystemClock implements Clock {
    public long nanos() {
        return System.nanoTime();
    }
}
