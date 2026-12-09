package exchange;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicLong;
import exchange.engine.MatchingEngine;
import exchange.model.OrderType;
import exchange.model.Side;
import exchange.model.Trade;

/** Demo: price-time matching with partial fills, a cancel, a market order, and two symbols in parallel. */
public class Main {
    public static void main(String[] args) throws Exception {
        MatchingEngine engine = new MatchingEngine(List.of("TCS", "INFY"));
        AtomicLong volume = new AtomicLong();
        engine.addListener(t -> volume.addAndGet(t.quantity()));

        engine.place("s1", "TCS", Side.SELL, OrderType.LIMIT, 10_000, 60).get();
        engine.place("s2", "TCS", Side.SELL, OrderType.LIMIT, 10_100, 80).get();
        engine.place("s3", "TCS", Side.SELL, OrderType.LIMIT, 10_100, 50).get();
        long s3 = engine.lastOrderId();
        System.out.println("Book: " + engine.depth("TCS"));

        List<Trade> fills = engine.place("b1", "TCS", Side.BUY, OrderType.LIMIT, 10_100, 100).get();
        System.out.println("Buy 100 @ ₹101 → " + fills);
        System.out.println("Book: " + engine.depth("TCS"));

        engine.cancel("TCS", s3).get();
        System.out.println("Cancel s3's order → " + engine.depth("TCS"));
        System.out.println("Market buy 100 → " + engine.place("b2", "TCS", Side.BUY, OrderType.MARKET, 0, 100).get() + " (rest cancelled: book empty)");

        List<CompletableFuture<List<Trade>>> all = new ArrayList<>();
        for (int i = 0; i < 1_000; i++) {
            String sym = i % 2 == 0 ? "TCS" : "INFY";
            Side side = (i / 2) % 2 == 0 ? Side.SELL : Side.BUY;
            all.add(engine.place("t" + i, sym, side, OrderType.LIMIT, 10_000, 10));
        }
        for (CompletableFuture<List<Trade>> f : all) f.get();
        System.out.println("1,000 more orders over two symbols, each matched on its own thread. Total traded: " + volume.get() + " shares, " + engine.eventsLogged() + " sequenced events logged");
    }
}
