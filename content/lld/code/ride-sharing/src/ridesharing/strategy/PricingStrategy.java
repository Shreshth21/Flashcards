package ridesharing.strategy;

import ridesharing.model.Ride;

public interface PricingStrategy {
    long farePaise(Ride ride, double minutes);
}
