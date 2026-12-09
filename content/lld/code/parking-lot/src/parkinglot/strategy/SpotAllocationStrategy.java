package parkinglot.strategy;

import java.util.List;
import java.util.Optional;
import parkinglot.model.Spot;
import parkinglot.model.Vehicle;
import parkinglot.service.ParkingFloor;

/** Strategy: which floor to try first. Swap it without touching ParkingLot. */
public interface SpotAllocationStrategy {
    Optional<Spot> allocate(List<ParkingFloor> floors, Vehicle vehicle);
}
