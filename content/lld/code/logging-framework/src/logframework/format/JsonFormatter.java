package logframework.format;

import logframework.core.LogMessage;

public class JsonFormatter implements Formatter {
    public String format(LogMessage m) {
        return "{\"time\":\"" + m.time() + "\",\"level\":\"" + m.level() + "\",\"logger\":\"" + m.logger()
                + "\",\"msg\":\"" + m.text().replace("\"", "\\\"") + "\"}";
    }
}
