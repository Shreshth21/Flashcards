package splitwise.service;

import java.util.ArrayList;
import java.util.List;
import splitwise.model.Expense;

/** Records expenses and keeps the balance sheet current. A new split type never changes this class. */
public class ExpenseService {
    private final List<Expense> expenses = new ArrayList<>();
    private final BalanceSheet sheet = new BalanceSheet();

    public void add(Expense e) {
        e.shares(); // validate before storing anything
        expenses.add(e);
        sheet.apply(e);
    }

    public BalanceSheet sheet() {
        return sheet;
    }

    public List<Expense> expenses() {
        return expenses;
    }
}
