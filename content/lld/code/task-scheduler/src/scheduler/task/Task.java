package scheduler.task;

/** The work itself: an object with run() (Command). */
@FunctionalInterface
public interface Task {
    void run() throws Exception;
}
