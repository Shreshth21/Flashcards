package logframework.core;

import java.time.Instant;

public record LogMessage(Instant time, LogLevel level, String logger, String thread, String text) {
}
