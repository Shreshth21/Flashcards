package logframework.appender;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import logframework.core.LogLevel;
import logframework.core.LogMessage;
import logframework.format.Formatter;

/** Stands in for a file: keeps lines in memory, with its own minimum level. */
public class MemoryAppender implements Appender {
    private final Formatter formatter;
    private final LogLevel min;
    private final List<String> lines = new CopyOnWriteArrayList<>();

    public MemoryAppender(Formatter formatter, LogLevel min) {
        this.formatter = formatter;
        this.min = min;
    }

    public void append(LogMessage m) {
        if (m.level().atLeast(min)) lines.add(formatter.format(m));
    }

    public List<String> lines() {
        return lines;
    }
}
