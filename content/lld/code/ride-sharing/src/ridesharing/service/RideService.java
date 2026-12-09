package ridesharing.service;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicInteger;
import ridesharing.geo.LocationIndex;
import ridesharing.model.Driver;
import ridesharing.model.Location;
import ridesharing.model.Ride;
import ridesharing.model.RideState;
import ridesharing.strategy.MatchingStrategy;
import ridesharing.strategy.PricingStrategy;

public class RideService {
    private static final int MAX_RINGS = 6;
    private final LocationIndex index;
    private final MatchingStrategy matching;
    private final PricingStrategy pricing;
    private final AtomicInteger ids = new AtomicInteger();

    public RideService(LocationIndex index, MatchingStrategy matching, PricingStrategy pricing) {
        this.index = index;
        this.matching = matching;
        this.pricing = pricing;
    }

    /**
     * Search the nearest cells first and widen ring by ring. Within a ring, take the best-ranked driver we can
     * atomically assign: others may be racing for the same drivers.
     */
    public Optional<Ride> request(String rider, Location pickup, Location drop) {
        Ride ride = new Ride("R" + ids.incrementAndGet(), rider, pickup, drop);
        for (int ring = 1; ring <= MAX_RINGS; ring++) {
            for (Driver d : matching.rank(ride, index.within(pickup, ring))) {
                if (d.tryAssign()) {
                    ride.setDriver(d);
                    ride.moveTo(RideState.ACCEPTED);
                    return Optional.of(ride);
                }
            }
        }
        ride.moveTo(RideState.CANCELLED);
        return Optional.empty();
    }

    public void start(Ride ride) {
        ride.moveTo(RideState.IN_PROGRESS);
    }

    public void complete(Ride ride, double minutes) {
        ride.setFare(pricing.farePaise(ride, minutes));
        ride.moveTo(RideState.COMPLETED);
        ride.driver().release();
        index.update(ride.driver(), ride.drop());
    }
}
