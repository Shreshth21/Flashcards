package elevator;

import java.util.List;
import elevator.dispatch.DispatchStrategy;
import elevator.model.Elevator;
import elevator.model.HallCall;

/** Hall calls go through the dispatcher; car calls go straight to that elevator. */
public class ElevatorSystem {
    private final List<Elevator> elevators;
    private final DispatchStrategy dispatcher;

    public ElevatorSystem(List<Elevator> elevators, DispatchStrategy dispatcher) {
        this.elevators = elevators;
        this.dispatcher = dispatcher;
    }

    public Elevator hallCall(HallCall call) {
        Elevator e = dispatcher.pick(call, elevators);
        e.addStop(call.floor());
        return e;
    }

    public void carCall(int elevatorId, int floor) {
        elevators.get(elevatorId).addStop(floor);
    }

    /** Advance the simulation one tick: every car moves at most one floor. */
    public void step() {
        for (Elevator e : elevators) e.step();
    }

    public boolean busy() {
        return elevators.stream().anyMatch(Elevator::hasStops);
    }

    public List<Elevator> elevators() {
        return elevators;
    }
}
