package parkinglot.model;

public class Car extends Vehicle {
    public Car(String plate) {
        super(plate);
    }

    @Override
    public VehicleType type() {
        return VehicleType.CAR;
    }
}
