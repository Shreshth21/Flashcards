package scheduler.trigger;

import java.util.OptionalLong;

/** Every period on the clock, from the planned start: an overrun doesn't shift the schedule. */
public class FixedRate implements Trigger {
    private final long periodMillis;
    private final int times;
    private int runs;

    public FixedRate(long periodMillis, int times) {
        this.periodMillis = periodMillis;
        this.times = times;
    }

    public OptionalLong first(long now) {
        return OptionalLong.of(now + periodMillis);
    }

    public OptionalLong next(long scheduledAt, long finishedAt) {
        return ++runs >= times ? OptionalLong.empty() : OptionalLong.of(scheduledAt + periodMillis);
    }
}
