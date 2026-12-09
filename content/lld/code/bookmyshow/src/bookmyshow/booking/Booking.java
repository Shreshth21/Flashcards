package bookmyshow.booking;

import java.util.List;
import bookmyshow.model.Show;

public class Booking {
    private final String id;
    private final String user;
    private final Show show;
    private final List<String> seats;
    private final long amount;
    private BookingState state = BookingState.PENDING;

    Booking(String id, String user, Show show, List<String> seats, long amount) {
        this.id = id;
        this.user = user;
        this.show = show;
        this.seats = List.copyOf(seats);
        this.amount = amount;
    }

    void moveTo(BookingState next) {
        boolean ok = state == BookingState.PENDING && next != BookingState.PENDING
                || state == BookingState.CONFIRMED && next == BookingState.CANCELLED;
        if (!ok) throw new IllegalStateException(state + " → " + next + " is not allowed");
        state = next;
    }

    public String id() {
        return id;
    }

    public String user() {
        return user;
    }

    public Show show() {
        return show;
    }

    public List<String> seats() {
        return seats;
    }

    public long amount() {
        return amount;
    }

    public BookingState state() {
        return state;
    }
}
