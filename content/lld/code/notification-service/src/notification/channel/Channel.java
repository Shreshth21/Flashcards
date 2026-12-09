package notification.channel;

import notification.model.Message;

/** Every channel sends the same way (Strategy). A new channel is a new class plus a factory entry. */
public interface Channel {
    void send(Message m) throws SendException;
}
