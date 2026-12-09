package parkinglot.service;

import java.time.Instant;
import java.util.Optional;
import parkinglot.model.Ticket;
import parkinglot.model.Vehicle;

/** An entry or exit gate. Several run at once on their own threads. */
public class Gate {
    private final String id;
    private final ParkingLot lot;

    public Gate(String id, ParkingLot lot) {
        this.id = id;
        this.lot = lot;
    }

    public Optional<Ticket> enter(Vehicle vehicle, Instant now) {
        Optional<Ticket> ticket = lot.park(vehicle, now);
        System.out.println(id + ": " + vehicle.plate() + " -> " + ticket.map(t -> t.spot().id() + " (" + t.id() + ")").orElse("lot full"));
        return ticket;
    }

    public long exit(Ticket ticket, Instant now) {
        long fee = lot.exit(ticket.id(), now);
        System.out.println(id + ": " + ticket.vehicle().plate() + " left " + ticket.spot().id() + ", fee Rs " + fee);
        return fee;
    }
}
