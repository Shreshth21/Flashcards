package ridesharing.strategy;

import java.util.List;
import ridesharing.model.Driver;
import ridesharing.model.Ride;

/** Orders candidates best first (Strategy): nearest, best rated, quickest to arrive… */
public interface MatchingStrategy {
    List<Driver> rank(Ride ride, List<Driver> candidates);
}
