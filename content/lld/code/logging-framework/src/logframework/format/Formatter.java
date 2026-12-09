package logframework.format;

import logframework.core.LogMessage;

public interface Formatter {
    String format(LogMessage m);
}
