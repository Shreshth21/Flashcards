package fooddelivery.pricing;

import java.util.ArrayList;
import java.util.List;

/** Adds (or takes off) an amount on top of whatever it wraps. */
public abstract class PriceDecorator implements Price {
    private final Price inner;

    protected PriceDecorator(Price inner) {
        this.inner = inner;
    }

    protected abstract long adjust(long runningTotal);

    protected abstract String label();

    public long total() {
        long before = inner.total();
        return before + adjust(before);
    }

    public List<String> lines() {
        List<String> out = new ArrayList<>(inner.lines());
        long delta = adjust(inner.total());
        out.add(label() + (delta < 0 ? " −₹" : " ₹") + Math.abs(delta) / 100);
        return out;
    }
}
