package ratelimiter.clock;

import java.util.concurrent.atomic.AtomicLong;

public class FakeClock implements Clock {
    private final AtomicLong now = new AtomicLong();

    public long nanos() {
        return now.get();
    }

    public void advanceMillis(long ms) {
        now.addAndGet(ms * 1_000_000);
    }
}
