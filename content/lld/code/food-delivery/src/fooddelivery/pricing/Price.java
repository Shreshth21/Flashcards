package fooddelivery.pricing;

import java.util.List;

/** Each line of the bill is a wrapper around the one before (Decorator). */
public interface Price {
    long total();

    List<String> lines();
}
