package parkinglot.strategy;

import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import parkinglot.model.Ticket;
import parkinglot.model.VehicleType;

/** A rate per started hour, by vehicle type; the first hour is always charged. */
public class HourlyPricing implements PricingStrategy {
    private final Map<VehicleType, Long> ratePerHour;

    public HourlyPricing(Map<VehicleType, Long> ratePerHour) {
        this.ratePerHour = Map.copyOf(ratePerHour);
    }

    @Override
    public long fee(Ticket ticket, Instant exitTime) {
        long minutes = Duration.between(ticket.entryTime(), exitTime).toMinutes();
        long hours = Math.max(1, (minutes + 59) / 60);
        return hours * ratePerHour.get(ticket.vehicle().type());
    }
}
