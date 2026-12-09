package scheduler.trigger;

import java.util.OptionalLong;

public class OneOff implements Trigger {
    private final long delayMillis;

    public OneOff(long delayMillis) {
        this.delayMillis = delayMillis;
    }

    public OptionalLong first(long now) {
        return OptionalLong.of(now + delayMillis);
    }

    public OptionalLong next(long scheduledAt, long finishedAt) {
        return OptionalLong.empty();
    }
}
