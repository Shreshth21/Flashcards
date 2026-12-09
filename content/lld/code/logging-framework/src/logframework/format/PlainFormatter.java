package logframework.format;

import logframework.core.LogMessage;

public class PlainFormatter implements Formatter {
    public String format(LogMessage m) {
        return m.time() + " " + m.level() + " [" + m.thread() + "] " + m.logger() + " - " + m.text();
    }
}
