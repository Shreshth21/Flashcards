package splitwise.split;

import java.util.Map;
import splitwise.model.User;

/** How an amount is shared. Each type validates itself and returns paise per user (Strategy). */
public interface Split {
    Map<User, Long> shares(long totalPaise);
}
