package library.model;

public enum MembershipType {
    STANDARD(3, 14), STUDENT(5, 21);

    private final int maxLoans;
    private final int loanDays;

    MembershipType(int maxLoans, int loanDays) {
        this.maxLoans = maxLoans;
        this.loanDays = loanDays;
    }

    public int maxLoans() {
        return maxLoans;
    }

    public int loanDays() {
        return loanDays;
    }
}
