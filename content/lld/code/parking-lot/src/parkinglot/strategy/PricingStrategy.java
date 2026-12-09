package parkinglot.strategy;

import java.time.Instant;
import parkinglot.model.Ticket;

/** Strategy: how a stay is charged. New pricing rules are new classes, not edits. */
public interface PricingStrategy {
    /** Fee in rupees. */
    long fee(Ticket ticket, Instant exitTime);
}
