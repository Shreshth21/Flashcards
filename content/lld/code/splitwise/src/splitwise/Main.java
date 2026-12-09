package splitwise;

import java.util.List;
import java.util.Map;
import splitwise.model.Expense;
import splitwise.model.User;
import splitwise.service.BalanceSheet;
import splitwise.service.ExpenseService;
import splitwise.split.EqualSplit;
import splitwise.split.ExactSplit;
import splitwise.split.PercentSplit;

/** Demo: three split types, pairwise balances, and simplified settle-up. */
public class Main {
    public static void main(String[] args) {
        User ana = new User("u1", "Ana"), ben = new User("u2", "Ben"), che = new User("u3", "Che");
        ExpenseService svc = new ExpenseService();
        svc.add(new Expense("Dinner", ana, 10_000, new EqualSplit(List.of(ana, ben, che))));
        System.out.println("Dinner ₹100 three ways: " + new EqualSplit(List.of(ana, ben, che)).shares(10_000).values() + " paise");
        svc.add(new Expense("Cab", ben, 60_000, new ExactSplit(Map.of(ana, 20_000L, ben, 10_000L, che, 30_000L))));
        svc.add(new Expense("Hotel", che, 300_000, new PercentSplit(Map.of(ana, 50.0, ben, 30.0, che, 20.0))));
        try {
            svc.add(new Expense("Typo", ana, 5_000, new ExactSplit(Map.of(ben, 1_000L))));
        } catch (IllegalArgumentException e) {
            System.out.println("Rejected: " + e.getMessage());
        }
        BalanceSheet s = svc.sheet();
        for (User u : List.of(ana, ben, che)) {
            StringBuilder sb = new StringBuilder();
            s.owedBy(u).forEach((o, amt) -> sb.append(" owes ").append(o.name()).append(' ').append(BalanceSheet.rupees(amt)).append(';'));
            System.out.println(u.name() + ": net " + BalanceSheet.rupees(s.net(u)) + sb);
        }
        System.out.println("Simplified: " + s.simplify());
    }
}
