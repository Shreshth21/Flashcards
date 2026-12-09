package logframework.appender;

import logframework.core.LogMessage;
import logframework.format.Formatter;

public class ConsoleAppender implements Appender {
    private final Formatter formatter;

    public ConsoleAppender(Formatter formatter) {
        this.formatter = formatter;
    }

    public void append(LogMessage m) {
        System.out.println(formatter.format(m));
    }
}
