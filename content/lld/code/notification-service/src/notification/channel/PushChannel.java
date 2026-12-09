package notification.channel;

import notification.model.Message;

/** Always fails, to show retries ending in the dead-letter store. */
public class PushChannel implements Channel {
    public void send(Message m) throws SendException {
        throw new SendException("device token expired");
    }
}
