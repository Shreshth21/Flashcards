package library.policy;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import library.model.Loan;

public class PerDayFinePolicy implements FinePolicy {
    private final long perDayPaise;
    private final long capPaise;

    public PerDayFinePolicy(long perDayPaise, long capPaise) {
        this.perDayPaise = perDayPaise;
        this.capPaise = capPaise;
    }

    public long finePaise(Loan loan, LocalDate returnedOn) {
        long late = Math.max(0, ChronoUnit.DAYS.between(loan.due(), returnedOn));
        return Math.min(capPaise, late * perDayPaise);
    }
}
