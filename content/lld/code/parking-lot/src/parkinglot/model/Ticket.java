package parkinglot.model;

import java.time.Instant;

/** Issued at entry; everything the exit gate needs to charge and free the spot. */
public record Ticket(String id, Vehicle vehicle, Spot spot, Instant entryTime) {
}
