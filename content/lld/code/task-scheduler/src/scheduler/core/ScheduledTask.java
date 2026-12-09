package scheduler.core;

import scheduler.task.Task;
import scheduler.trigger.Trigger;

public final class ScheduledTask {
    final String id;
    final Task task;
    final Trigger trigger;
    volatile long nextRun;
    volatile TaskState state = TaskState.SCHEDULED;
    int attempts;

    ScheduledTask(String id, Task task, Trigger trigger, long nextRun) {
        this.id = id;
        this.task = task;
        this.trigger = trigger;
        this.nextRun = nextRun;
    }

    public String id() {
        return id;
    }

    public TaskState state() {
        return state;
    }
}
