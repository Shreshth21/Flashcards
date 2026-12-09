package elevator;

import java.util.List;
import elevator.dispatch.NearestCarStrategy;
import elevator.model.Direction;
import elevator.model.Elevator;
import elevator.model.HallCall;

/** Demo: two cars, hall calls dispatched by cost, and one car serving stops in LOOK order. */
public class Main {
    public static void main(String[] args) {
        Elevator a = new Elevator(0, 0);
        Elevator b = new Elevator(1, 9);
        StringBuilder trace = new StringBuilder();
        a.addListener((id, floor, dir) -> {
            if (id == 0) trace.append(floor).append(' ');
        });
        ElevatorSystem sys = new ElevatorSystem(List.of(a, b), new NearestCarStrategy());

        System.out.println("Call at 2 going up → car " + sys.hallCall(new HallCall(2, Direction.UP)).id());
        System.out.println("Call at 8 going down → car " + sys.hallCall(new HallCall(8, Direction.DOWN)).id());
        sys.carCall(0, 6);
        sys.carCall(0, 4);
        sys.step();
        sys.step();
        sys.carCall(0, 1); // behind car 0: served after it turns round
        System.out.println("Call at 5 going up → car " + sys.hallCall(new HallCall(5, Direction.UP)).id() + " (car 0 is on its way up)");
        while (sys.busy()) sys.step();
        System.out.println("Car 0 floors visited: " + trace.toString().trim());
        b.setMaintenance(true);
        System.out.println("Car 1 in maintenance; call at 9 → car " + sys.hallCall(new HallCall(9, Direction.DOWN)).id());
    }
}
