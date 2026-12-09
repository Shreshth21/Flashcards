package bookmyshow.model;

import java.time.Instant;

/** One seat in one show. Only touched under the show's lock. */
public class ShowSeat {
    private final Seat seat;
    private SeatStatus status = SeatStatus.AVAILABLE;
    private String heldBy;
    private Instant holdUntil;

    ShowSeat(Seat seat) {
        this.seat = seat;
    }

    /** An expired hold counts as free: no sweeper needed for correctness. */
    boolean isFree(Instant now) {
        return status == SeatStatus.AVAILABLE || (status == SeatStatus.HELD && now.isAfter(holdUntil));
    }

    void hold(String bookingId, Instant until) {
        status = SeatStatus.HELD;
        heldBy = bookingId;
        holdUntil = until;
    }

    boolean heldBy(String bookingId, Instant now) {
        return status == SeatStatus.HELD && bookingId.equals(heldBy) && !now.isAfter(holdUntil);
    }

    void book() {
        status = SeatStatus.BOOKED;
    }

    void release() {
        status = SeatStatus.AVAILABLE;
        heldBy = null;
        holdUntil = null;
    }

    public Seat seat() {
        return seat;
    }

    public SeatStatus status() {
        return status;
    }
}
