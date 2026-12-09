package bookmyshow.model;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.locks.ReentrantLock;

/** Holds the seats for one screening. Holding is all-or-nothing under the show's lock. */
public class Show {
    private final String id;
    private final String movie;
    private final Map<String, ShowSeat> seats = new LinkedHashMap<>();
    private final ReentrantLock lock = new ReentrantLock();
    private final List<SeatListener> listeners = new ArrayList<>();

    public Show(String id, String movie, List<Seat> layout) {
        this.id = id;
        this.movie = movie;
        for (Seat s : layout) seats.put(s.id(), new ShowSeat(s));
    }

    public void addListener(SeatListener l) {
        listeners.add(l);
    }

    public boolean hold(List<String> seatIds, String bookingId, Instant now, Duration ttl) {
        lock.lock();
        try {
            for (String id : seatIds) {
                ShowSeat s = seats.get(id);
                if (s == null || !s.isFree(now)) return false; // one taken → hold none
            }
            for (String id : seatIds) seats.get(id).hold(bookingId, now.plus(ttl));
        } finally {
            lock.unlock();
        }
        notifyListeners(seatIds, SeatStatus.HELD);
        return true;
    }

    /** Confirm only if this booking still holds every seat (the hold may have expired). */
    public boolean book(List<String> seatIds, String bookingId, Instant now) {
        lock.lock();
        try {
            for (String id : seatIds) if (!seats.get(id).heldBy(bookingId, now)) return false;
            for (String id : seatIds) seats.get(id).book();
        } finally {
            lock.unlock();
        }
        notifyListeners(seatIds, SeatStatus.BOOKED);
        return true;
    }

    public void release(List<String> seatIds, String bookingId, Instant now) {
        lock.lock();
        try {
            for (String id : seatIds) if (seats.get(id).heldBy(bookingId, now) || seats.get(id).status() == SeatStatus.BOOKED) seats.get(id).release();
        } finally {
            lock.unlock();
        }
        notifyListeners(seatIds, SeatStatus.AVAILABLE);
    }

    public long price(List<String> seatIds) {
        return seatIds.stream().mapToLong(id -> seats.get(id).seat().type().price()).sum();
    }

    public String id() {
        return id;
    }

    public String movie() {
        return movie;
    }

    // Open seat maps are told outside the lock.
    private void notifyListeners(List<String> seatIds, SeatStatus status) {
        for (SeatListener l : listeners) l.onChange(id, seatIds, status);
    }
}
