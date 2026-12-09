package splitwise.split;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import splitwise.model.User;

/** Leftover paise go to the first people, so the parts always add up exactly. */
public class EqualSplit implements Split {
    private final List<User> users;

    public EqualSplit(List<User> users) {
        if (users.isEmpty()) throw new IllegalArgumentException("Nobody to split with");
        this.users = users;
    }

    public Map<User, Long> shares(long total) {
        Map<User, Long> out = new LinkedHashMap<>();
        long base = total / users.size(), extra = total % users.size();
        for (int i = 0; i < users.size(); i++) out.put(users.get(i), base + (i < extra ? 1 : 0));
        return out;
    }
}
