package elevator.dispatch;

import java.util.List;
import elevator.model.Elevator;
import elevator.model.HallCall;

/** Which car answers a hall call. Swappable (Strategy): nearest, zoning, energy saving… */
public interface DispatchStrategy {
    Elevator pick(HallCall call, List<Elevator> elevators);
}
