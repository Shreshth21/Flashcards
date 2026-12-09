package scheduler.trigger;

import java.util.OptionalLong;

/** A pause after each run finishes. */
public class FixedDelay implements Trigger {
    private final long delayMillis;
    private final int times;
    private int runs;

    public FixedDelay(long delayMillis, int times) {
        this.delayMillis = delayMillis;
        this.times = times;
    }

    public OptionalLong first(long now) {
        return OptionalLong.of(now + delayMillis);
    }

    public OptionalLong next(long scheduledAt, long finishedAt) {
        return ++runs >= times ? OptionalLong.empty() : OptionalLong.of(finishedAt + delayMillis);
    }
}
