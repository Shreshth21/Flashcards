package ridesharing.strategy;

import java.util.Comparator;
import java.util.List;
import ridesharing.model.Driver;
import ridesharing.model.Ride;

public class NearestMatching implements MatchingStrategy {
    public List<Driver> rank(Ride ride, List<Driver> candidates) {
        return candidates.stream().sorted(Comparator.comparingDouble(d -> d.location().km(ride.pickup()))).toList();
    }
}
