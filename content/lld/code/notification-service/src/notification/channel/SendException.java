package notification.channel;

public class SendException extends Exception {
    private static final long serialVersionUID = 1L;

    public SendException(String message) {
        super(message);
    }
}
