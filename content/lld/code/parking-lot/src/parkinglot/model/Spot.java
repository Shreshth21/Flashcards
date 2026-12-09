package parkinglot.model;

/** One parking spot. Only ParkingFloor changes it, under the floor's lock. */
public class Spot {
    private final String id;
    private final SpotType type;
    private final int floor;
    private Vehicle vehicle;

    public Spot(String id, SpotType type, int floor) {
        this.id = id;
        this.type = type;
        this.floor = floor;
    }

    public String id() { return id; }
    public SpotType type() { return type; }
    public int floor() { return floor; }
    public boolean isFree() { return vehicle == null; }

    public void occupy(Vehicle v) {
        if (!isFree()) throw new IllegalStateException(id + " is taken");
        vehicle = v;
    }

    public void free() {
        vehicle = null;
    }
}
