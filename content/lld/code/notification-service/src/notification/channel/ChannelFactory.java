package notification.channel;

import java.util.EnumMap;
import java.util.Map;
import notification.model.ChannelType;

/** One place that maps a channel type to its sender. */
public class ChannelFactory {
    private final Map<ChannelType, Channel> channels = new EnumMap<>(ChannelType.class);

    public ChannelFactory register(ChannelType type, Channel channel) {
        channels.put(type, channel);
        return this;
    }

    public Channel of(ChannelType type) {
        Channel c = channels.get(type);
        if (c == null) throw new IllegalArgumentException("No channel for " + type);
        return c;
    }
}
