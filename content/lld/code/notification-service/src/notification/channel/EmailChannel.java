package notification.channel;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import notification.model.Message;

public class EmailChannel implements Channel {
    private final List<Message> sent = new CopyOnWriteArrayList<>();

    public void send(Message m) {
        sent.add(m);
    }

    public List<Message> sent() {
        return sent;
    }
}
