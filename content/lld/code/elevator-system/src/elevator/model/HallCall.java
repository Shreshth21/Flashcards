package elevator.model;

/** Someone on a floor pressed up or down. */
public record HallCall(int floor, Direction direction) {
}
