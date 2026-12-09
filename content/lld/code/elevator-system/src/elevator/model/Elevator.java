package elevator.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.TreeSet;

/**
 * LOOK scheduling: keep going while there are stops ahead, then turn round.
 * Up stops ascend, down stops descend, so the next stop is always first in its set.
 */
public class Elevator {
    private final int id;
    private final TreeSet<Integer> upStops = new TreeSet<>();
    private final TreeSet<Integer> downStops = new TreeSet<>(Collections.reverseOrder());
    private final List<ElevatorListener> listeners = new ArrayList<>();
    private int floor;
    private Direction direction = Direction.IDLE;
    private ElevatorState state = ElevatorState.IDLE;

    public Elevator(int id, int startFloor) {
        this.id = id;
        this.floor = startFloor;
    }

    public void addListener(ElevatorListener l) {
        listeners.add(l);
    }

    public void addStop(int target) {
        if (state == ElevatorState.MAINTENANCE) throw new IllegalStateException("Elevator " + id + " is in maintenance");
        if (target == floor && state != ElevatorState.MOVING) {
            state = ElevatorState.DOORS_OPEN;
            return;
        }
        if (target > floor) upStops.add(target);
        else downStops.add(target);
        if (direction == Direction.IDLE) direction = target > floor ? Direction.UP : Direction.DOWN;
    }

    /** One tick: close doors, or move one floor and open doors if this floor is a stop. */
    public void step() {
        if (state == ElevatorState.MAINTENANCE) return;
        if (state == ElevatorState.DOORS_OPEN) state = upStops.isEmpty() && downStops.isEmpty() ? ElevatorState.IDLE : ElevatorState.MOVING;
        if (direction == Direction.UP && upStops.isEmpty() && !downStops.isEmpty()) direction = Direction.DOWN;
        if (direction == Direction.DOWN && downStops.isEmpty() && !upStops.isEmpty()) direction = Direction.UP;
        if (upStops.isEmpty() && downStops.isEmpty()) {
            direction = Direction.IDLE;
            if (state != ElevatorState.DOORS_OPEN) state = ElevatorState.IDLE;
            return;
        }
        state = ElevatorState.MOVING;
        floor += direction == Direction.UP ? 1 : -1;
        TreeSet<Integer> stops = direction == Direction.UP ? upStops : downStops;
        if (stops.remove(floor)) state = ElevatorState.DOORS_OPEN;
        // A stop on the other list at this floor (passed while going the other way) is served too.
        if ((direction == Direction.UP ? downStops : upStops).remove(floor)) state = ElevatorState.DOORS_OPEN;
        for (ElevatorListener l : listeners) l.onFloor(id, floor, direction);
    }

    public void setMaintenance(boolean on) {
        state = on ? ElevatorState.MAINTENANCE : ElevatorState.IDLE;
        if (on) {
            upStops.clear();
            downStops.clear();
            direction = Direction.IDLE;
        }
    }

    public int id() {
        return id;
    }

    public int floor() {
        return floor;
    }

    public Direction direction() {
        return direction;
    }

    public ElevatorState state() {
        return state;
    }

    public boolean hasStops() {
        return !upStops.isEmpty() || !downStops.isEmpty();
    }
}
