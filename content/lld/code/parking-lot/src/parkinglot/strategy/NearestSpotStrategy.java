package parkinglot.strategy;

import java.util.List;
import java.util.Optional;
import parkinglot.model.Spot;
import parkinglot.model.Vehicle;
import parkinglot.service.ParkingFloor;

/** Lowest floor first. Each floor hands out its spots atomically, so no two gates get the same one. */
public class NearestSpotStrategy implements SpotAllocationStrategy {
    @Override
    public Optional<Spot> allocate(List<ParkingFloor> floors, Vehicle vehicle) {
        for (ParkingFloor floor : floors) {
            Optional<Spot> spot = floor.assign(vehicle);
            if (spot.isPresent()) return spot;
        }
        return Optional.empty();
    }
}
