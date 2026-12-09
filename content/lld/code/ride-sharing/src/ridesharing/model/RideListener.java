package ridesharing.model;

/** Rider and driver apps follow the ride (Observer). */
public interface RideListener {
    void onChange(Ride ride);
}
