package logframework.core;

/** Ordered: a logger set to INFO drops DEBUG. */
public enum LogLevel {
    DEBUG, INFO, WARN, ERROR;

    public boolean atLeast(LogLevel other) {
        return compareTo(other) >= 0;
    }
}
