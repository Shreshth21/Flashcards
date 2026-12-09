package ridesharing.model;

import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;

public class Ride {
    private static final Map<RideState, List<RideState>> NEXT = Map.of(
            RideState.REQUESTED, List.of(RideState.ACCEPTED, RideState.CANCELLED),
            RideState.ACCEPTED, List.of(RideState.IN_PROGRESS, RideState.CANCELLED),
            RideState.IN_PROGRESS, List.of(RideState.COMPLETED));
    private final String id;
    private final String rider;
    private final Location pickup;
    private final Location drop;
    private final List<RideListener> listeners = new CopyOnWriteArrayList<>();
    private RideState state = RideState.REQUESTED;
    private Driver driver;
    private long farePaise;

    public Ride(String id, String rider, Location pickup, Location drop) {
        this.id = id;
        this.rider = rider;
        this.pickup = pickup;
        this.drop = drop;
    }

    public synchronized void moveTo(RideState next) {
        if (!NEXT.getOrDefault(state, List.of()).contains(next)) throw new IllegalStateException(state + " → " + next + " is not allowed");
        state = next;
        for (RideListener l : listeners) l.onChange(this);
    }

    public void addListener(RideListener l) {
        listeners.add(l);
    }

    public String id() {
        return id;
    }

    public String rider() {
        return rider;
    }

    public Location pickup() {
        return pickup;
    }

    public Location drop() {
        return drop;
    }

    public RideState state() {
        return state;
    }

    public Driver driver() {
        return driver;
    }

    public void setDriver(Driver d) {
        driver = d;
    }

    public long fare() {
        return farePaise;
    }

    public void setFare(long paise) {
        farePaise = paise;
    }
}
