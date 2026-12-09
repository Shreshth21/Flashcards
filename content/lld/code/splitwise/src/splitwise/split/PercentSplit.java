package splitwise.split;

import java.util.LinkedHashMap;
import java.util.Map;
import splitwise.model.User;

public class PercentSplit implements Split {
    private final Map<User, Double> percents;

    public PercentSplit(Map<User, Double> percents) {
        this.percents = new LinkedHashMap<>(percents);
    }

    public Map<User, Long> shares(long total) {
        double sum = percents.values().stream().mapToDouble(Double::doubleValue).sum();
        if (Math.abs(sum - 100) > 1e-9) throw new IllegalArgumentException("Percentages add up to " + sum);
        Map<User, Long> out = new LinkedHashMap<>();
        long given = 0;
        User last = null;
        for (Map.Entry<User, Double> e : percents.entrySet()) {
            long part = Math.round(total * e.getValue() / 100);
            out.put(e.getKey(), part);
            given += part;
            last = e.getKey();
        }
        out.merge(last, total - given, Long::sum); // rounding remainder, so the total is exact
        return out;
    }
}
