package logframework.core;

import java.util.concurrent.ConcurrentHashMap;

/** One shared factory; one Logger per name, cached. Parents come from the dotted name. */
public final class LoggerFactory {
    private static final LoggerFactory INSTANCE = new LoggerFactory();
    private final ConcurrentHashMap<String, Logger> loggers = new ConcurrentHashMap<>();
    private final Logger root = new Logger("root", null, LogLevel.INFO);

    private LoggerFactory() {
    }

    public static LoggerFactory get() {
        return INSTANCE;
    }

    public Logger root() {
        return root;
    }

    public Logger logger(String name) {
        return loggers.computeIfAbsent(name, n -> {
            int dot = n.lastIndexOf('.');
            Logger parent = dot < 0 ? root : logger(n.substring(0, dot));
            return new Logger(n, parent, null);
        });
    }
}
