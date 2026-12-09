package notification.channel;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;
import notification.model.Message;

/** A flaky gateway for the demo: the first `failures` sends throw. */
public class SmsChannel implements Channel {
    private final AtomicInteger failuresLeft;
    private final List<Message> sent = new CopyOnWriteArrayList<>();

    public SmsChannel(int failures) {
        this.failuresLeft = new AtomicInteger(failures);
    }

    public void send(Message m) throws SendException {
        if (failuresLeft.getAndDecrement() > 0) throw new SendException("gateway timeout");
        sent.add(m);
    }

    public List<Message> sent() {
        return sent;
    }
}
