package hotel.model;

public class Booking {
    private final String id;
    private final String guest;
    private final Room room;
    private final Stay stay;
    private final long pricePaise;
    private BookingState state = BookingState.RESERVED;

    public Booking(String id, String guest, Room room, Stay stay, long pricePaise) {
        this.id = id;
        this.guest = guest;
        this.room = room;
        this.stay = stay;
        this.pricePaise = pricePaise;
    }

    /** Only these moves are allowed: reserved → checked in → checked out, or reserved → cancelled. */
    public void moveTo(BookingState next) {
        boolean ok = switch (state) {
            case RESERVED -> next == BookingState.CHECKED_IN || next == BookingState.CANCELLED;
            case CHECKED_IN -> next == BookingState.CHECKED_OUT;
            default -> false;
        };
        if (!ok) throw new IllegalStateException(state + " → " + next + " is not allowed");
        state = next;
    }

    public String id() {
        return id;
    }

    public String guest() {
        return guest;
    }

    public Room room() {
        return room;
    }

    public Stay stay() {
        return stay;
    }

    public long price() {
        return pricePaise;
    }

    public BookingState state() {
        return state;
    }
}
