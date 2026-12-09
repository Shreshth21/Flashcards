package parkinglot.model;

public class Truck extends Vehicle {
    public Truck(String plate) {
        super(plate);
    }

    @Override
    public VehicleType type() {
        return VehicleType.TRUCK;
    }
}
