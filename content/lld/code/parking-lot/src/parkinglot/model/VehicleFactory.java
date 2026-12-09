package parkinglot.model;

/** Factory: the gate reads a type from the camera or the attendant and gets the right Vehicle. */
public final class VehicleFactory {
    private VehicleFactory() {
    }

    public static Vehicle create(VehicleType type, String plate) {
        return switch (type) {
            case BIKE -> new Bike(plate);
            case CAR -> new Car(plate);
            case TRUCK -> new Truck(plate);
        };
    }
}
