package parkinglot.model;

/** A vehicle at the gate. Subclasses only say which type they are. */
public abstract class Vehicle {
    private final String plate;

    protected Vehicle(String plate) {
        this.plate = plate;
    }

    public String plate() {
        return plate;
    }

    public abstract VehicleType type();

    public SpotType spotType() {
        return type().spotType();
    }
}
