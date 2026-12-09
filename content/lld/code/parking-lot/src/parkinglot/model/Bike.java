package parkinglot.model;

public class Bike extends Vehicle {
    public Bike(String plate) {
        super(plate);
    }

    @Override
    public VehicleType type() {
        return VehicleType.BIKE;
    }
}
