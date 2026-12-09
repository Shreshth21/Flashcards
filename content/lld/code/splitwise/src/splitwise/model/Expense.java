package splitwise.model;

import java.util.Map;
import splitwise.split.Split;

/** Stored as it happened, so balances can always be rebuilt (and an expense edited or deleted). */
public record Expense(String description, User paidBy, long amountPaise, Split split) {
    public Map<User, Long> shares() {
        return split.shares(amountPaise);
    }
}
