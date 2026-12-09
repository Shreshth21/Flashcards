package library.model;

import java.time.LocalDate;

public class Loan {
    private final BookCopy copy;
    private final Member member;
    private final LocalDate issued;
    private final LocalDate due;
    private LocalDate returned;

    public Loan(BookCopy copy, Member member, LocalDate issued, LocalDate due) {
        this.copy = copy;
        this.member = member;
        this.issued = issued;
        this.due = due;
    }

    public BookCopy copy() {
        return copy;
    }

    public Member member() {
        return member;
    }

    public LocalDate issued() {
        return issued;
    }

    public LocalDate due() {
        return due;
    }

    public LocalDate returned() {
        return returned;
    }

    public void close(LocalDate on) {
        returned = on;
    }
}
