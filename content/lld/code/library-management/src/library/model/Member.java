package library.model;

import java.util.ArrayList;
import java.util.List;

public class Member {
    private final String id;
    private final String name;
    private final MembershipType type;
    private final List<Loan> activeLoans = new ArrayList<>();
    private long unpaidFinesPaise;

    public Member(String id, String name, MembershipType type) {
        this.id = id;
        this.name = name;
        this.type = type;
    }

    public String id() {
        return id;
    }

    public String name() {
        return name;
    }

    public MembershipType type() {
        return type;
    }

    public List<Loan> activeLoans() {
        return activeLoans;
    }

    public long unpaidFines() {
        return unpaidFinesPaise;
    }

    public void addFine(long paise) {
        unpaidFinesPaise += paise;
    }

    public void payFines() {
        unpaidFinesPaise = 0;
    }
}
