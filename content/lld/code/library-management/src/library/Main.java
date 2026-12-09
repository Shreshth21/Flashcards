package library;

import java.time.LocalDate;
import java.util.Map;
import library.model.Book;
import library.model.Member;
import library.model.MembershipType;
import library.policy.PerDayFinePolicy;
import library.service.LibraryService;

/** Demo: search, borrow the only copy, reserve it, a late return with a fine, then the reserver borrows. */
public class Main {
    public static void main(String[] args) {
        LibraryService lib = new LibraryService(
                Map.of(MembershipType.STANDARD, new PerDayFinePolicy(1_000, 50_000), MembershipType.STUDENT, new PerDayFinePolicy(500, 20_000)),
                (member, book) -> System.out.println("  notify " + member.name() + ": '" + book.title() + "' is ready for you"));
        Book ddia = new Book("978-1449373320", "Designing Data-Intensive Applications", "Martin Kleppmann");
        lib.addCopy(ddia, "C-001");
        Member ana = new Member("m1", "Ana", MembershipType.STANDARD);
        Member ben = new Member("m2", "Ben", MembershipType.STUDENT);
        LocalDate day0 = LocalDate.of(2026, 12, 1);

        System.out.println("Search 'kleppmann': " + lib.search("kleppmann").stream().map(Book::title).toList());
        var loan = lib.checkout(ana, lib.availableCopy(ddia, ana).orElseThrow(), day0);
        System.out.println("Ana borrows C-001, due " + loan.due());
        lib.reserve(ben, ddia);
        System.out.println("Ben reserves it");
        long fine = lib.returnCopy("C-001", loan.due().plusDays(3));
        System.out.println("Ana returns 3 days late: fine ₹" + fine / 100);
        try {
            lib.checkout(ana, lib.availableCopy(ddia, ben).orElseThrow(), day0.plusDays(20));
        } catch (IllegalStateException e) {
            System.out.println("Ana tries again: " + e.getMessage());
        }
        var benLoan = lib.checkout(ben, lib.availableCopy(ddia, ben).orElseThrow(), day0.plusDays(20));
        System.out.println("Ben borrows the held copy, due " + benLoan.due() + " (students get 21 days)");
    }
}
