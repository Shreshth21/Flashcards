package logframework.appender;

import logframework.core.LogMessage;

/** Where logs go (Strategy). A new destination is a new class; Logger doesn't change. */
public interface Appender {
    void append(LogMessage m);
}
