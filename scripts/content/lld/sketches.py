"""Short Java sketches for pattern and principle pages: fragments that show the shape, not full programs.
lldlib.pattern() uses these when a page passes no code of its own. Key: pattern slug → (file name, code)."""

SKETCHES = {
    # ---------------------------------------------------------------- SOLID
    'srp': ('Invoice.java', '''
// Before: three reasons to change in one class
class Invoice {
    long total() { /* sum lines, tax */ }
    String print() { /* layout */ }
    void save() { /* SQL */ }
}

// After: one job each
class Invoice { long total() { /* sum lines, tax */ } }
class InvoicePrinter { String print(Invoice i) { /* layout */ } }
class InvoiceRepository { void save(Invoice i) { /* SQL */ } }'''),
    'ocp': ('Discount.java', '''
// Before: every new discount edits checkout
long apply(String type, long amt) {
    switch (type) { case "FLAT": … case "PERCENT": … }
}

// After: a new discount is a new class
interface Discount { long apply(long amount); }
class Flat implements Discount { public long apply(long a) { return a - 5_000; } }
class Percent implements Discount { public long apply(long a) { return a * 90 / 100; } }

class Checkout {
    long total(long amount, Discount d) { return d.apply(amount); }   // never edited
}'''),
    'lsp': ('Bird.java', '''
// Breaks Liskov: callers of Bird.fly() blow up on a Penguin
class Bird { void fly() { /* … */ } }
class Penguin extends Bird {
    @Override void fly() { throw new UnsupportedOperationException(); }
}

// Fix: only promise what every subclass can do
abstract class Bird { abstract void move(); }
interface Flying { void fly(); }
class Sparrow extends Bird implements Flying { /* … */ }
class Penguin extends Bird { void move() { /* swim */ } }'''),
    'isp': ('Printer.java', '''
// Before: a fat interface forces stubs
interface Machine { void print(Doc d); void scan(Doc d); void fax(Doc d); }
class SimplePrinter implements Machine {
    public void scan(Doc d) { throw new UnsupportedOperationException(); }   // forced
    /* … */
}

// After: small interfaces; take only what you need
interface Printer { void print(Doc d); }
interface Scanner { void scan(Doc d); }
class SimplePrinter implements Printer { public void print(Doc d) { /* … */ } }
class OfficeMachine implements Printer, Scanner { /* … */ }'''),
    'dip': ('OrderService.java', '''
// Before: business logic tied to one database
class OrderService {
    private final MySqlOrderRepo repo = new MySqlOrderRepo();
}

// After: depend on an interface; the concrete class is passed in
interface OrderRepository { void save(Order o); }

class OrderService {
    private final OrderRepository repo;
    OrderService(OrderRepository repo) { this.repo = repo; }   // MySQL in prod, in-memory in tests
}'''),
    # ---------------------------------------------------------------- other principles
    'dry': ('Tax.java', '''
// Before: the same rule in two places, waiting to drift apart
class Cart { long total() { return sub + sub * 18 / 100; } }
class Invoice { long total() { return amt + amt * 18 / 100; } }

// After: the rule has one home
final class Tax {
    static final int GST_PERCENT = 18;
    static long withGst(long amount) { return amount + amount * GST_PERCENT / 100; }
}
class Cart { long total() { return Tax.withGst(sub); } }
class Invoice { long total() { return Tax.withGst(amt); } }'''),
    'kiss': ('Greeting.java', '''
// Over-built for a one-line job
Greeter g = new GreeterFactoryProvider().factory("default")
        .create(new GreeterConfig.Builder().build());
g.greet(new GreetRequest("Ana"));

// Simple until a real need appears
static String greet(String name) { return "Hi " + name; }'''),
    'yagni': ('Split.java', '''
// Built "for later": nobody asked for currencies or plugins
class ExpenseService {
    private final CurrencyConverter converter;      // only rupees today
    private final PluginLoader plugins;             // zero plugins
    private final RateCache rates;                  // caching rates nobody fetches
}

// What today's requirement needs
class ExpenseService {
    void add(Expense e) { /* equal and exact splits, in paise */ }
}'''),
    'composition-over-inheritance': ('Button.java', '''
// Inheritance: one subclass per combination
class RedSmallButton extends Button { }
class RedLargeButton extends Button { }
class BlueSmallButton extends Button { }   // … and so on

// Composition: hold the parts, combine freely, even swap at runtime
class Button {
    private Color color;
    private Size size;
    Button(Color color, Size size) { this.color = color; this.size = size; }
    void setColor(Color c) { this.color = c; }
}'''),
    'law-of-demeter': ('Checkout.java', '''
// Reaches through strangers: depends on how Customer and Wallet are built
order.getCustomer().getWallet().debit(order.getTotal());

// Tell, don't ask: the nearest object does the work
order.pay();

class Order {
    void pay() { customer.pay(total()); }
}
class Customer {
    void pay(long amount) { wallet.debit(amount); }
}'''),
    # ---------------------------------------------------------------- OOP basics
    'oop-pillars': ('Account.java', '''
abstract class Account {                         // abstraction: what, not how
    private long balance;                        // encapsulation: only methods change it

    void deposit(long amt) {
        if (amt <= 0) throw new IllegalArgumentException();
        balance += amt;
    }
    long balance() { return balance; }
    abstract long monthlyFee();                  // each kind decides
}

class Savings extends Account {                  // inheritance
    @Override long monthlyFee() { return 0; }
}
class Current extends Account {
    @Override long monthlyFee() { return 50_000; }
}

Account a = new Current();
a.monthlyFee();                                  // polymorphism: Current's version runs'''),
    'interface-vs-abstract': ('Vehicle.java', '''
// Interface: a capability unrelated classes can share; a class may have many
interface Chargeable { void charge(long paise); }

// Abstract class: shared state and code for one family; a class extends only one
abstract class Vehicle {
    protected final String plate;                // state
    Vehicle(String plate) { this.plate = plate; }
    String plate() { return plate; }             // shared code
    abstract SpotType spotType();                // each subclass decides
}

class ElectricCar extends Vehicle implements Chargeable {
    ElectricCar(String plate) { super(plate); }
    SpotType spotType() { return SpotType.COMPACT; }
    public void charge(long paise) { /* … */ }
}'''),
    'coupling-cohesion': ('Notifier.java', '''
// Tight coupling, low cohesion: one class knows SMTP details and also does billing
class OrderManager {
    void place(Order o) {
        /* pricing … stock … */
        new SmtpClient("smtp.example.com", 587).send(o.email(), "Placed");
    }
}

// Loose coupling: talk through a small interface. High cohesion: each class does one job.
interface Notifier { void orderPlaced(Order o); }

class OrderService {
    private final Notifier notifier;
    OrderService(Notifier notifier) { this.notifier = notifier; }
    void place(Order o) { /* pricing … stock … */ notifier.orderPlaced(o); }
}
class EmailNotifier implements Notifier { /* SMTP lives only here */ }'''),
    # ---------------------------------------------------------------- creational
    'builder': ('HttpRequest.java', '''
final class HttpRequest {
    private final String url;
    private final Map<String, String> headers;
    private final Duration timeout;
    private final int retries;

    private HttpRequest(Builder b) { url = b.url; headers = Map.copyOf(b.headers); timeout = b.timeout; retries = b.retries; }

    static Builder to(String url) { return new Builder(url); }

    static final class Builder {
        private final String url;
        private final Map<String, String> headers = new HashMap<>();
        private Duration timeout = Duration.ofSeconds(10);
        private int retries;

        private Builder(String url) { this.url = url; }
        Builder header(String k, String v) { headers.put(k, v); return this; }
        Builder timeout(Duration t) { timeout = t; return this; }
        Builder retries(int n) { retries = n; return this; }

        HttpRequest build() {                       // validate once, all fields known
            if (retries < 0) throw new IllegalArgumentException("retries");
            return new HttpRequest(this);
        }
    }
}

HttpRequest r = HttpRequest.to("https://api.example.com").header("Auth", "…").retries(3).build();'''),
    # ---------------------------------------------------------------- structural
    'adapter': ('RazorpayAdapter.java', '''
// What our code expects
interface PaymentGateway { boolean charge(String orderId, long paise); }

// The vendor SDK we can't change (different shape)
class RazorpayClient { PaymentResult makePayment(Money m, String ref) { /* … */ } }

// The adapter: implements ours, translates to theirs
class RazorpayAdapter implements PaymentGateway {
    private final RazorpayClient client;
    RazorpayAdapter(RazorpayClient client) { this.client = client; }

    public boolean charge(String orderId, long paise) {
        PaymentResult r = client.makePayment(Money.ofPaise(paise, "INR"), orderId);
        return r.status() == PaymentResult.Status.CAPTURED;
    }
}'''),
    'decorator': ('Price.java', '''
interface Price { long total(); }

record ItemsTotal(long amount) implements Price {
    public long total() { return amount; }
}

record Coupon(Price inner, int percent) implements Price {     // same interface, wraps one
    public long total() { return inner.total() * (100 - percent) / 100; }
}

record Tax(Price inner, int percent) implements Price {
    public long total() { long t = inner.total(); return t + t * percent / 100; }
}

// Stack in the order the rule says: coupon first, then tax
Price bill = new Tax(new Coupon(new ItemsTotal(56_000), 20), 5);'''),
    'facade': ('CheckoutFacade.java', '''
// Callers used to do all of this, in this order, every time
class CheckoutFacade {
    private final Inventory inventory;
    private final Payments payments;
    private final Shipping shipping;
    private final Notifier notifier;

    CheckoutFacade(Inventory i, Payments p, Shipping s, Notifier n) { inventory = i; payments = p; shipping = s; notifier = n; }

    OrderId checkout(Cart cart, Card card) {
        inventory.reserve(cart.items());
        payments.charge(card, cart.total());
        OrderId id = shipping.schedule(cart);
        notifier.orderPlaced(id);
        return id;
    }
}'''),
    'proxy': ('LazyImage.java', '''
interface Image { void draw(); }

class DiskImage implements Image {                   // costly to create
    DiskImage(Path file) { /* reads megabytes from disk */ }
    public void draw() { /* … */ }
}

class LazyImage implements Image {                   // virtual proxy: same interface
    private final Path file;
    private DiskImage real;
    LazyImage(Path file) { this.file = file; }

    public void draw() {
        if (real == null) real = new DiskImage(file);   // created on first use
        real.draw();
    }
}'''),
    # ---------------------------------------------------------------- behavioural
    'state': ('VendingMachine.java', '''
interface State { void insert(Coin c); void select(String slot); }

class Idle implements State {
    private final VendingMachine m;
    Idle(VendingMachine m) { this.m = m; }
    public void insert(Coin c) { m.add(c); m.setState(m.hasMoney()); }
    public void select(String slot) { m.show("Insert money first"); }
}

class HasMoney implements State {
    private final VendingMachine m;
    HasMoney(VendingMachine m) { this.m = m; }
    public void insert(Coin c) { m.add(c); }
    public void select(String slot) { m.dispense(slot); m.setState(m.idle()); }
}

class VendingMachine {
    private State state = new Idle(this);
    void insert(Coin c) { state.insert(c); }          // no switch on a status field
    void select(String slot) { state.select(slot); }
    /* setState, idle(), hasMoney(), add, dispense, show … */
}'''),
    'command': ('Editor.java', '''
interface Command { void execute(); void undo(); }

class InsertText implements Command {
    private final Document doc;
    private final int at;
    private final String text;
    InsertText(Document doc, int at, String text) { this.doc = doc; this.at = at; this.text = text; }
    public void execute() { doc.insert(at, text); }
    public void undo() { doc.delete(at, text.length()); }      // knows how to reverse itself
}

class Editor {
    private final Deque<Command> done = new ArrayDeque<>();
    private final Deque<Command> undone = new ArrayDeque<>();

    void run(Command c) { c.execute(); done.push(c); undone.clear(); }
    void undo() { Command c = done.pop(); c.undo(); undone.push(c); }
    void redo() { Command c = undone.pop(); c.execute(); done.push(c); }
}'''),
    'chain-of-responsibility': ('Handler.java', '''
abstract class Handler {
    private Handler next;
    Handler then(Handler n) { next = n; return n; }

    void handle(Request r) {
        if (check(r) && next != null) next.handle(r);   // pass on, or stop here
    }
    protected abstract boolean check(Request r);
}

class Auth extends Handler { protected boolean check(Request r) { return r.hasValidToken(); } }
class RateLimit extends Handler { protected boolean check(Request r) { return limiter.allow(r.client()); } }
class Validate extends Handler { protected boolean check(Request r) { return r.body() != null; } }

Handler chain = new Auth();
chain.then(new RateLimit()).then(new Validate());   // reorder or add without editing the others
chain.handle(request);'''),
    'template-method': ('Exporter.java', '''
abstract class Exporter {
    // The skeleton is fixed (final): subclasses can't reorder the steps
    final void export(Query q) {
        List<Row> rows = fetch(q);
        rows = filter(rows);
        byte[] out = format(rows);       // the step that varies
        save(out);
    }

    private List<Row> fetch(Query q) { /* … */ }
    protected List<Row> filter(List<Row> rows) { return rows; }   // a hook with a default
    protected abstract byte[] format(List<Row> rows);
    private void save(byte[] out) { /* … */ }
}

class CsvExporter extends Exporter { protected byte[] format(List<Row> rows) { /* commas */ } }
class PdfExporter extends Exporter { protected byte[] format(List<Row> rows) { /* pages */ } }'''),
    # ---------------------------------------------------------------- concurrency
    'locks': ('Account.java', '''
class Account {
    private final long id;
    private final ReentrantLock lock = new ReentrantLock();
    private long balance;
    /* … */
}

// Check-then-act as one atomic step; locks always taken in id order, so no deadlock
static void transfer(Account a, Account b, long amt) {
    Account first = a.id < b.id ? a : b, second = first == a ? b : a;
    first.lock.lock();
    try {
        second.lock.lock();
        try {
            if (a.balance < amt) throw new IllegalStateException("Insufficient funds");
            a.balance -= amt;
            b.balance += amt;
        } finally {
            second.lock.unlock();
        }
    } finally {
        first.lock.unlock();
    }
}'''),
    'optimistic-locking': ('Seat.java', '''
// In the database: update only if nobody changed the row since we read it
//   UPDATE show_seat SET status = 'HELD', version = version + 1
//   WHERE id = ? AND version = ?          -- 0 rows updated → someone else won

// In memory: compare-and-set does the same
class Seat {
    private final AtomicReference<Status> status = new AtomicReference<>(Status.FREE);

    boolean tryHold() {
        return status.compareAndSet(Status.FREE, Status.HELD);   // no lock held, one winner
    }
}

// On a lost race: reload and retry, or tell the user it's taken
if (!seat.tryHold()) return Result.taken();'''),
    'producer-consumer': ('Mailer.java', '''
class Mailer {
    private static final Email POISON = new Email(null, null);
    private final BlockingQueue<Email> queue = new ArrayBlockingQueue<>(10_000);   // bounded

    // Producer: the request thread returns at once
    boolean send(Email e) {
        return queue.offer(e);            // false when full: reject (or put() to wait)
    }

    // Consumer: a worker thread does the slow part
    void workerLoop() throws InterruptedException {
        while (true) {
            Email e = queue.take();       // waits while empty
            if (e == POISON) return;      // clean shutdown
            smtp.deliver(e);
        }
    }

    void shutdown() throws InterruptedException { queue.put(POISON); }
}'''),
}
