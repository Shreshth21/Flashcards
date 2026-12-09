package splitwise.service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import splitwise.model.Expense;
import splitwise.model.User;

/** Net balance per user (positive: is owed). Pairwise debts and simplification both come from here. */
public class BalanceSheet {
    private final Map<User, Long> net = new HashMap<>();
    private final Map<User, Map<User, Long>> owes = new HashMap<>();

    public void apply(Expense e) {
        for (Map.Entry<User, Long> s : e.shares().entrySet()) {
            User u = s.getKey();
            long amt = s.getValue();
            if (u.equals(e.paidBy())) continue;
            net.merge(u, -amt, Long::sum);
            net.merge(e.paidBy(), amt, Long::sum);
            owes.computeIfAbsent(u, k -> new HashMap<>()).merge(e.paidBy(), amt, Long::sum);
            owes.computeIfAbsent(e.paidBy(), k -> new HashMap<>()).merge(u, -amt, Long::sum);
        }
    }

    public long net(User u) {
        return net.getOrDefault(u, 0L);
    }

    /** What u owes others (positive) after netting each pair. */
    public Map<User, Long> owedBy(User u) {
        Map<User, Long> out = new HashMap<>();
        owes.getOrDefault(u, Map.of()).forEach((other, amt) -> {
            if (amt > 0) out.put(other, amt);
        });
        return out;
    }

    /** Greedy: settle the biggest debtor with the biggest creditor until everyone is square. At most n − 1 payments. */
    public List<String> simplify() {
        PriorityQueue<long[]> creditors = new PriorityQueue<>(Comparator.comparingLong((long[] a) -> -a[1]));
        PriorityQueue<long[]> debtors = new PriorityQueue<>(Comparator.comparingLong((long[] a) -> -a[1]));
        List<User> users = new ArrayList<>(net.keySet());
        for (int i = 0; i < users.size(); i++) {
            long v = net.get(users.get(i));
            if (v > 0) creditors.add(new long[] {i, v});
            if (v < 0) debtors.add(new long[] {i, -v});
        }
        List<String> payments = new ArrayList<>();
        while (!creditors.isEmpty() && !debtors.isEmpty()) {
            long[] c = creditors.poll(), d = debtors.poll();
            long pay = Math.min(c[1], d[1]);
            payments.add(users.get((int) d[0]).name() + " pays " + users.get((int) c[0]).name() + " " + rupees(pay));
            if (c[1] > pay) creditors.add(new long[] {c[0], c[1] - pay});
            if (d[1] > pay) debtors.add(new long[] {d[0], d[1] - pay});
        }
        return payments;
    }

    public static String rupees(long paise) {
        long a = Math.abs(paise);
        return (paise < 0 ? "−₹" : "₹") + a / 100 + "." + String.format("%02d", a % 100);
    }
}
