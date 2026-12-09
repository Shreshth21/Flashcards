package pubsub.model;

public record Message(long offset, String key, String payload) {
}
