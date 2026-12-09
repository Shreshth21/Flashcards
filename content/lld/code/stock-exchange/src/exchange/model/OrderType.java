package exchange.model;

/** LIMIT rests on the book if not filled; MARKET takes what it can and the rest is cancelled. */
public enum OrderType {
    LIMIT, MARKET
}
