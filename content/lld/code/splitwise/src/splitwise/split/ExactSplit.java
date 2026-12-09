package splitwise.split;

import java.util.LinkedHashMap;
import java.util.Map;
import splitwise.model.User;

public class ExactSplit implements Split {
    private final Map<User, Long> amounts;

    public ExactSplit(Map<User, Long> amounts) {
        this.amounts = new LinkedHashMap<>(amounts);
    }

    public Map<User, Long> shares(long total) {
        long sum = amounts.values().stream().mapToLong(Long::longValue).sum();
        if (sum != total) throw new IllegalArgumentException("Exact amounts add up to " + sum + ", not " + total);
        return amounts;
    }
}
