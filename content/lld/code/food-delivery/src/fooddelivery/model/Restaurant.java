package fooddelivery.model;

import java.util.Map;

public record Restaurant(String id, String name, Location location, Map<String, MenuItem> menu) {
}
