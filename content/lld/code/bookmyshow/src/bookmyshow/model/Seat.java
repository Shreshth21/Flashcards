package bookmyshow.model;

/** A physical seat on a screen. Its status lives per show, in ShowSeat. */
public record Seat(String id, SeatType type) {
}
