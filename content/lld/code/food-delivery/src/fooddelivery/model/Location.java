package fooddelivery.model;

public record Location(double x, double y) {
    public double distance(Location o) {
        return Math.hypot(x - o.x, y - o.y);
    }
}
