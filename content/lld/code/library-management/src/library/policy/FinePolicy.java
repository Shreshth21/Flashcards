package library.policy;

import java.time.LocalDate;
import library.model.Loan;

/** Fine rules per membership type (Strategy). */
public interface FinePolicy {
    long finePaise(Loan loan, LocalDate returnedOn);
}
