package notification.model;

import java.util.Map;

/** idempotencyKey: the caller's id for this notification; a repeat is ignored. */
public record Notification(String idempotencyKey, String userId, String template, Map<String, String> data, Priority priority) {
}
