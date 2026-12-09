package pubsub.broker;

import pubsub.model.Message;

/** Throwing means "not processed": the offset doesn't move and the message is delivered again. */
public interface Subscriber {
    void onMessage(Message m) throws Exception;
}
