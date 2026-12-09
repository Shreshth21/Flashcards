package ridesharing.strategy;

import java.util.function.DoubleSupplier;
import ridesharing.model.Ride;

/** base + per km + per minute, × surge (demand vs free drivers near the pickup). */
public class SurgePricing implements PricingStrategy {
    private final DoubleSupplier surge;

    public SurgePricing(DoubleSupplier surge) {
        this.surge = surge;
    }

    public long farePaise(Ride r, double minutes) {
        double km = r.pickup().km(r.drop());
        double rupees = (50 + 12 * km + 2 * minutes) * surge.getAsDouble();
        return Math.round(rupees * 100);
    }
}
