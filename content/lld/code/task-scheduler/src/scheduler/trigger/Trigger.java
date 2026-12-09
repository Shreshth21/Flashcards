package scheduler.trigger;

import java.util.OptionalLong;

/** When a task runs next (Strategy). Empty = never again. Times are millis on the scheduler's clock. */
public interface Trigger {
    OptionalLong first(long now);

    OptionalLong next(long scheduledAt, long finishedAt);
}
