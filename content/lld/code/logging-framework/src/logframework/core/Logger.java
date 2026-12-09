package logframework.core;

import java.time.Instant;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import logframework.appender.Appender;

/** Filters by level first, then hands the message to its appenders and, unless told not to, its parent's. */
public class Logger {
    private final String name;
    private final Logger parent;
    private final List<Appender> appenders = new CopyOnWriteArrayList<>();
    private volatile LogLevel level;
    private volatile boolean additive = true;

    Logger(String name, Logger parent, LogLevel level) {
        this.name = name;
        this.parent = parent;
        this.level = level;
    }

    public void setLevel(LogLevel level) {
        this.level = level;
    }

    public void addAppender(Appender a) {
        appenders.add(a);
    }

    public void setAdditive(boolean additive) {
        this.additive = additive;
    }

    public void debug(String text) {
        log(LogLevel.DEBUG, text);
    }

    public void info(String text) {
        log(LogLevel.INFO, text);
    }

    public void warn(String text) {
        log(LogLevel.WARN, text);
    }

    public void error(String text) {
        log(LogLevel.ERROR, text);
    }

    private void log(LogLevel l, String text) {
        // Cheap when disabled: return before building anything.
        if (!l.atLeast(effectiveLevel())) return;
        LogMessage m = new LogMessage(Instant.now(), l, name, Thread.currentThread().getName(), text);
        // Chain of responsibility up the hierarchy: com.app.db → com.app → root.
        for (Logger lg = this; lg != null; lg = lg.parent) {
            for (Appender a : lg.appenders) a.append(m);
            if (!lg.additive) break;
        }
    }

    private LogLevel effectiveLevel() {
        for (Logger lg = this; lg != null; lg = lg.parent) if (lg.level != null) return lg.level;
        return LogLevel.INFO;
    }
}
