package elevator.model;

/** What the car is doing; each state allows different actions (doors open only when stopped). */
public enum ElevatorState {
    IDLE, MOVING, DOORS_OPEN, MAINTENANCE
}
