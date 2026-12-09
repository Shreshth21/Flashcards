package parkinglot.service;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import parkinglot.model.Spot;
import parkinglot.model.Ticket;
import parkinglot.model.Vehicle;
import parkinglot.strategy.PricingStrategy;
import parkinglot.strategy.SpotAllocationStrategy;

/**
 * The lot: issues tickets at entry, charges and frees spots at exit. Gates share one instance.
 * Its collaborators are passed in (dependency inversion), so tests can use fakes.
 */
public class ParkingLot {
    private final List<ParkingFloor> floors;
    private final SpotAllocationStrategy allocation;
    private final PricingStrategy pricing;
    private final PaymentService payments;
    private final Map<String, Ticket> active = new ConcurrentHashMap<>();
    private final AtomicLong nextTicket = new AtomicLong(1);

    public ParkingLot(List<ParkingFloor> floors, SpotAllocationStrategy allocation, PricingStrategy pricing, PaymentService payments) {
        this.floors = List.copyOf(floors);
        this.allocation = allocation;
        this.pricing = pricing;
        this.payments = payments;
    }

    /** Empty when every fitting spot is taken. */
    public Optional<Ticket> park(Vehicle vehicle, Instant now) {
        Optional<Spot> spot = allocation.allocate(floors, vehicle);
        if (spot.isEmpty()) return Optional.empty();
        Ticket ticket = new Ticket("T" + nextTicket.getAndIncrement(), vehicle, spot.get(), now);
        active.put(ticket.id(), ticket);
        return Optional.of(ticket);
    }

    /** Charges the stay and frees the spot. Returns the fee, or -1 if payment failed (the car stays). */
    public long exit(String ticketId, Instant now) {
        Ticket ticket = active.get(ticketId);
        if (ticket == null) throw new IllegalArgumentException("Unknown ticket " + ticketId);
        long fee = pricing.fee(ticket, now);
        if (!payments.pay(ticketId, fee)) return -1;
        // remove() succeeds once, so two exit gates can't both free the same spot.
        if (active.remove(ticketId) != null) floorOf(ticket.spot()).release(ticket.spot());
        return fee;
    }

    private ParkingFloor floorOf(Spot spot) {
        return floors.stream().filter(f -> f.number() == spot.floor()).findFirst().orElseThrow();
    }
}
