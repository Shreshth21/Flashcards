package ridesharing.model;

public record Location(double lat, double lon) {
    /** Haversine distance in km. */
    public double km(Location o) {
        double la1 = Math.toRadians(lat), la2 = Math.toRadians(o.lat), dla = la2 - la1, dlo = Math.toRadians(o.lon - lon);
        double h = Math.sin(dla / 2) * Math.sin(dla / 2) + Math.cos(la1) * Math.cos(la2) * Math.sin(dlo / 2) * Math.sin(dlo / 2);
        return 2 * 6371 * Math.asin(Math.sqrt(h));
    }
}
