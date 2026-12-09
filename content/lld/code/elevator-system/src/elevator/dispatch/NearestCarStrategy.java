package elevator.dispatch;

import java.util.Comparator;
import java.util.List;
import elevator.model.Direction;
import elevator.model.Elevator;
import elevator.model.ElevatorState;
import elevator.model.HallCall;

/** Prefer a car already heading to the floor in the same direction, then an idle one, by distance. */
public class NearestCarStrategy implements DispatchStrategy {
    private static final int MOVING_AWAY_PENALTY = 1_000;

    public Elevator pick(HallCall call, List<Elevator> elevators) {
        return elevators.stream()
                .filter(e -> e.state() != ElevatorState.MAINTENANCE)
                .min(Comparator.comparingInt(e -> cost(e, call)))
                .orElseThrow(() -> new IllegalStateException("No elevator available"));
    }

    private int cost(Elevator e, HallCall call) {
        int distance = Math.abs(e.floor() - call.floor());
        if (e.direction() == Direction.IDLE) return distance;
        boolean onTheWay = e.direction() == Direction.UP ? call.floor() >= e.floor() : call.floor() <= e.floor();
        if (onTheWay && e.direction() == call.direction()) return distance;
        return distance + MOVING_AWAY_PENALTY;
    }
}
