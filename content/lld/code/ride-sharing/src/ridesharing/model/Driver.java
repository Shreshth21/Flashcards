package ridesharing.model;

import java.util.concurrent.atomic.AtomicReference;

/** Status is compare-and-set: two rides can't grab the same driver. */
public class Driver {
    private final String id;
    private final double rating;
    private final AtomicReference<DriverStatus> status = new AtomicReference<>(DriverStatus.AVAILABLE);
    private volatile Location location;

    public Driver(String id, double rating, Location location) {
        this.id = id;
        this.rating = rating;
        this.location = location;
    }

    public boolean tryAssign() {
        return status.compareAndSet(DriverStatus.AVAILABLE, DriverStatus.ON_TRIP);
    }

    public void release() {
        status.set(DriverStatus.AVAILABLE);
    }

    public String id() {
        return id;
    }

    public double rating() {
        return rating;
    }

    public DriverStatus status() {
        return status.get();
    }

    public Location location() {
        return location;
    }

    public void moveTo(Location l) {
        location = l;
    }
}
