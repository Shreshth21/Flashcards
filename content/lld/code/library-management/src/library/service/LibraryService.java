package library.service;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import library.model.Book;
import library.model.BookCopy;
import library.model.CopyStatus;
import library.model.Loan;
import library.model.Member;
import library.model.MembershipType;
import library.notify.Notifier;
import library.policy.FinePolicy;

/** The rules that span members, copies and reservations live here, not in the entities. */
public class LibraryService {
    private final Map<String, Book> books = new HashMap<>();
    private final Map<String, BookCopy> copies = new HashMap<>();
    private final Map<String, Loan> openLoans = new HashMap<>();
    private final Map<MembershipType, FinePolicy> finePolicies;
    private final Notifier notifier;

    public LibraryService(Map<MembershipType, FinePolicy> finePolicies, Notifier notifier) {
        this.finePolicies = finePolicies;
        this.notifier = notifier;
    }

    public void addCopy(Book book, String barcode) {
        books.putIfAbsent(book.isbn(), book);
        copies.put(barcode, new BookCopy(barcode, book));
    }

    public List<Book> search(String text) {
        String t = text.toLowerCase();
        return books.values().stream().filter(b -> b.title().toLowerCase().contains(t) || b.author().toLowerCase().contains(t)).toList();
    }

    public Optional<BookCopy> availableCopy(Book book, Member forMember) {
        return copies.values().stream().filter(c -> c.book() == book)
                .filter(c -> c.status() == CopyStatus.AVAILABLE || (c.status() == CopyStatus.ON_HOLD && c.heldFor() == forMember))
                .findFirst();
    }

    public Loan checkout(Member m, BookCopy copy, LocalDate today) {
        if (m.unpaidFines() > 0) throw new IllegalStateException(m.name() + " has unpaid fines");
        if (m.activeLoans().size() >= m.type().maxLoans()) throw new IllegalStateException(m.name() + " is at the loan limit");
        boolean heldForThem = copy.status() == CopyStatus.ON_HOLD && copy.heldFor() == m;
        if (copy.status() != CopyStatus.AVAILABLE && !heldForThem) throw new IllegalStateException(copy.barcode() + " is not available");
        Loan loan = new Loan(copy, m, today, today.plusDays(m.type().loanDays()));
        copy.setStatus(CopyStatus.ON_LOAN, null);
        m.activeLoans().add(loan);
        openLoans.put(copy.barcode(), loan);
        if (heldForThem) copy.book().reservations().remove(m);
        return loan;
    }

    public long returnCopy(String barcode, LocalDate today) {
        Loan loan = openLoans.remove(barcode);
        if (loan == null) throw new IllegalStateException(barcode + " is not on loan");
        loan.close(today);
        Member m = loan.member();
        m.activeLoans().remove(loan);
        long fine = finePolicies.get(m.type()).finePaise(loan, today);
        m.addFine(fine);
        BookCopy copy = loan.copy();
        Member next = copy.book().reservations().peek();
        if (next != null) {
            copy.setStatus(CopyStatus.ON_HOLD, next);
            notifier.bookReady(next, copy.book());
        } else {
            copy.setStatus(CopyStatus.AVAILABLE, null);
        }
        return fine;
    }

    public void reserve(Member m, Book book) {
        if (availableCopy(book, m).isPresent()) throw new IllegalStateException("A copy is on the shelf: borrow it");
        if (!book.reservations().contains(m)) book.reservations().add(m);
    }

    public List<Loan> openLoans() {
        return new ArrayList<>(openLoans.values());
    }
}
