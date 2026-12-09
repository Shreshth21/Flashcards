package elevator.model;

/** Floor displays observe elevators (Observer). */
public interface ElevatorListener {
    void onFloor(int elevatorId, int floor, Direction direction);
}
