package notification.service;

import java.util.List;
import notification.model.ChannelType;

public interface PreferenceStore {
    List<ChannelType> channels(String userId, String template);

    String address(String userId, ChannelType channel);
}
