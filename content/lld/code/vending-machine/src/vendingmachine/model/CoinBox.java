package vendingmachine.model;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** The coins inside the machine. Change is greedy, largest coin first, from what is actually there. */
public class CoinBox {
    private final Map<Coin, Integer> coins = new EnumMap<>(Coin.class);

    public void add(Coin c, int count) {
        coins.merge(c, count, Integer::sum);
    }

    public void addAll(List<Coin> inserted) {
        for (Coin c : inserted) add(c, 1);
    }

    /** The coins for this amount, or empty if they can't be made. Nothing is removed until take(). */
    public Optional<List<Coin>> plan(long amount) {
        List<Coin> out = new ArrayList<>();
        Map<Coin, Integer> left = new EnumMap<>(coins);
        Coin[] values = Coin.values();
        for (int i = values.length - 1; i >= 0 && amount > 0; i--) {
            Coin c = values[i];
            while (amount >= c.paise() && left.getOrDefault(c, 0) > 0) {
                amount -= c.paise();
                left.merge(c, -1, Integer::sum);
                out.add(c);
            }
        }
        return amount == 0 ? Optional.of(out) : Optional.empty();
    }

    public void take(List<Coin> change) {
        for (Coin c : change) coins.merge(c, -1, Integer::sum);
    }
}
