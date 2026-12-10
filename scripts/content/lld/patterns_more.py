"""The patterns and principles without code sketches (the first nine are in build.py). Imported by build.py
after every problem has registered the patterns it uses."""
from lldlib import cards_of, pattern, sections

# ---------------------------------------------------------------- Principles
pattern('dry', 'DRY', 'Don\'t repeat yourself: every rule or fact has one home.', sections(
    ('In one line', 'A rule, a constant or a calculation lives in one place, so a change to it is a change in one place.'),
    ('Spot a violation', ['The same validation copied into three services.', 'A magic number (0.18 for tax) repeated across files.', 'Two places work out the same price, and drift apart.']),
    ('Trap', ['Not everything that looks alike is the same knowledge. Merging two pieces that change for different reasons couples them: a little duplication beats the wrong abstraction.']),
), cards_of(
    ('DRY: what exactly should not be repeated?', 'Knowledge, not lines of code: a business rule, a constant or a calculation should have one source.'),
    ('DRY: when is duplicated code fine?', 'When two pieces only look alike but change for different reasons. Merging them would tie unrelated features together.'),
))

pattern('kiss', 'KISS', 'Keep it simple: the plainest design that meets today\'s requirements.', sections(
    ('In one line', 'Prefer fewer classes, fewer layers and obvious names. Complexity has to earn its place.'),
    ('In a machine-coding round', ['A working, clear core flow beats a half-built framework.', 'Add an interface where the requirements or follow-ups suggest change (pricing, matching), not everywhere.', 'Say out loud where you would extend, instead of building it.']),
    ('Spot a violation', ['Interfaces with one implementation and no reason to vary.', 'Factories of factories.', 'Generic, configurable code for a single case.']),
), cards_of(
    ('KISS: what does it mean in a 90-minute machine-coding round?', 'Get the core flow working with clear classes first. Put interfaces only where change is likely, and keep the rest concrete.'),
    ('KISS vs "make it extensible": how do you balance them?', 'Make the parts the requirements and follow-ups point at swappable; keep everything else plain. Name the other extension points aloud instead of building them.'),
))

pattern('yagni', 'YAGNI', 'You aren\'t gonna need it: don\'t build features or hooks nobody asked for.', sections(
    ('In one line', 'Build for the requirements you have, not the ones you imagine.'),
    ('Spot a violation', ['Config options nobody sets.', 'A plugin system for one plugin.', 'Parameters and fields kept "for later".']),
    ('Balance', ['YAGNI is about features. Keeping code easy to change (small classes, interfaces where change is likely) is still good design.']),
), cards_of(
    ('YAGNI vs open/closed: aren\'t they in conflict?', 'No. Open/closed says make likely changes easy; YAGNI says build nothing beyond today\'s needs. Put seams where change is likely, and build no features ahead of time.'),
    ('YAGNI: give an example from an LLD round.', 'Adding several currencies, a plugin loader and a persistence layer to Splitwise when you were asked for equal and exact splits in rupees.'),
))

pattern('composition-over-inheritance', 'Composition over inheritance', 'Build behaviour by holding objects, not by extending classes.', sections(
    ('In one line', 'Prefer "has a" (hold an interface and delegate to it) over "is a" (subclass to reuse code).'),
    ('Why', ['Subclasses depend on the parent\'s internals, so parent changes break them.', 'Every combination of features needs its own subclass.', 'Inherited behaviour is fixed; a held object can be swapped at runtime.']),
    ('Still use inheritance when', ['There is a true is-a relation, and every subclass can stand in for the parent (Liskov).']),
), cards_of(
    ('Composition over inheritance: why does inheritance lead to too many classes?', 'Every combination of features needs a subclass (RedLargeButton, BlueSmallButton…). With composition, a Button holds a Color and a Size, so features combine freely.'),
    ('Composition over inheritance: when is inheritance still right?', 'For a true is-a relation with a stable parent, where every subclass can stand in for it, like Shape → Circle.'),
))

pattern('law-of-demeter', 'Law of Demeter', 'Talk to your friends, not to strangers.', sections(
    ('In one line', 'A method calls methods only on itself, its fields, its parameters and objects it creates; not on objects those return.'),
    ('Spot a violation', ['Chains like order.getCustomer().getWallet().debit(amount).', 'A class that knows how three other classes are built inside.']),
    ('Fix', ['Tell, don\'t ask: have the nearest object do the work (customer.pay(amount), order.shippingCity()).']),
), cards_of(
    ('Law of Demeter: what does order.getCustomer().getWallet().debit(x) break, and how do you fix it?', 'The caller reaches through two strangers and depends on how they are built. Tell the nearest object to do it: customer.pay(x).'),
    ('Law of Demeter: is every chain of dots a violation?', 'No. Builders and streams return the same object or plain values by design. The rule is about reaching into other objects\' internals.'),
))

# ---------------------------------------------------------------- OOP basics
pattern('oop-pillars', 'The four pillars of OOP', 'Encapsulation, abstraction, inheritance and polymorphism.', sections(
    ('The four', [
        'Encapsulation: data is private and changes only through methods that keep it valid.',
        'Abstraction: show what an object does and hide how (an interface).',
        'Inheritance: a subclass reuses and extends a parent.',
        'Polymorphism: one call, different behaviour depending on the object it lands on.',
    ]),
    ('In an LLD round', ['Interviewers listen for these words in your reasoning: "Vehicle is abstract, each subclass overrides…", "the balance is private, only deposit and withdraw change it".']),
), cards_of(
    ('OOP: encapsulation vs abstraction?', 'Encapsulation hides data and protects its rules (private fields, methods that validate). Abstraction hides complexity behind a simple contract (an interface).'),
    ('OOP: what is runtime polymorphism, in one line of code?', 'Shape s = new Circle(); s.area() runs Circle\'s area: the method is chosen by the object\'s real type while running.'),
    ('OOP: overloading vs overriding?', 'Overloading: same name, different parameters, chosen at compile time. Overriding: a subclass redefines a parent\'s method, chosen at runtime.'),
))

pattern('interface-vs-abstract', 'Interface vs abstract class', 'A contract many classes can sign, or a shared base for one family.', sections(
    ('Interface', ['A contract without state; since Java 8 it may have default methods.', 'A class can implement many.']),
    ('Abstract class', ['Shared fields and code plus abstract methods.', 'A class can extend only one.']),
    ('How to choose', ['Interface for a capability unrelated classes share (Comparable, PaymentMethod).', 'Abstract class for a family that shares state and code (Vehicle with its plate).', 'Often both: the interface is the type, an abstract base class shares code.']),
), cards_of(
    ('Interface or abstract class: how do you choose?', 'Interface when unrelated classes share a capability, or one class needs several. Abstract class when related classes share state and code.'),
    ('Can a Java interface contain code now?', 'Yes: default and static methods (and private ones since Java 9), but no instance fields, so it still can\'t hold state.'),
))

pattern('coupling-cohesion', 'Coupling and cohesion', 'Low coupling between classes, high cohesion inside each.', sections(
    ('Definitions', ['Cohesion: how closely a class\'s parts belong together. High means everything serves one job.', 'Coupling: how much a class depends on others\' details. Low means they talk through small interfaces.']),
    ('Aim for', 'High cohesion and low coupling, so a change stays inside one class.'),
    ('Spot a problem', ['Changing one class forces changes in many others (tight coupling).', 'A class whose methods have little to do with each other (low cohesion).']),
), cards_of(
    ('Coupling and cohesion: define each in one line.', 'Coupling: how much a class depends on others. Cohesion: how well a class\'s own parts belong together. You want low coupling and high cohesion.'),
    ('Which principles and patterns lower coupling?', 'Dependency inversion (depend on interfaces), the Law of Demeter, Observer (the subject doesn\'t know its listeners) and Facade (one entry point).'),
))

# ---------------------------------------------------------------- Creational
pattern('builder', 'Builder', 'Assemble an object with many optional parts, step by step.', sections(
    ('What it is', 'A separate builder collects the fields through readable methods; build() checks them once and creates the object, often immutable.'),
    ('Reach for it when', ['A constructor would need many parameters, several optional.', 'You want immutable objects.', 'You see telescoping constructors.']),
    ('Look-alikes', ['Factory: decides which class to create.', 'Builder: assembles one class.']),
), cards_of(
    ('Builder: what problem does it solve?', 'Constructors with many optional parameters. The builder names each part and validates once in build(), often producing an immutable object.'),
    ('Builder: where does validation go, and why?', 'In build(): every field is known then, so rules across fields (end after start) are checked once and an invalid object is never created.'),
))

# ---------------------------------------------------------------- Structural
pattern('adapter', 'Adapter', 'Make an existing class fit the interface your code expects.', sections(
    ('What it is', 'A wrapper that implements your interface and translates each call to a class with a different one: a vendor SDK, a legacy library.'),
    ('Reach for it when', ['Plugging in a payment gateway, an old library or a third-party API whose shape doesn\'t match yours.']),
    ('Look-alikes', ['Decorator: same interface, adds behaviour.', 'Facade: a new, simpler interface over many classes.', 'Proxy: same interface, controls access.']),
), cards_of(
    ('Adapter: when do you reach for it?', 'When a class you can\'t change (a vendor SDK) has the wrong interface. Wrap it in a class that implements yours and translates the calls.'),
    ('Adapter vs Facade?', 'An Adapter converts one interface into another that callers already expect. A Facade offers a new, simpler interface over a whole subsystem.'),
))

pattern('decorator', 'Decorator', 'Wrap an object to add behaviour, keeping its interface, and stack the wrappers.', sections(
    ('What it is', 'A class with the same interface as the object it wraps: it delegates to it and adds something before or after. Wrappers stack.'),
    ('Reach for it when', ['Features combine freely: toppings on a pizza, coupons and taxes on a price, logging plus retries plus caching around a client.']),
    ('Look-alikes', ['Proxy: same shape, but controls access.', 'Adapter: changes the interface.', 'Inheritance: would need a subclass for every combination.']),
), cards_of(
    ('Decorator: how does it avoid a subclass for every combination?', 'Each feature is one wrapper with the same interface; they stack at runtime: new Tax(new Coupon(new ItemsTotal(cart))).'),
    ('Decorator vs Proxy?', 'Same structure. A decorator adds features and is stacked by the caller; a proxy controls access to one real object (lazy loading, caching, permission checks).'),
    ('Decorator: does the order of the wrappers matter?', 'Yes. A coupon before tax gives a different total from tax before the coupon, so build the chain in the order the rule says.'),
))

pattern('facade', 'Facade', 'One simple entry point in front of a complicated subsystem.', sections(
    ('What it is', 'A class with a few high-level methods that calls the many classes behind it in the right order.'),
    ('Reach for it when', ['Callers keep calling the same five classes in sequence: place an order means inventory, payment, shipping and email.']),
    ('Note', ['The classes behind it stay usable directly: a facade is a convenience, not a wall.']),
), cards_of(
    ('Facade: what does it give callers?', 'One simple method (checkout(cart)) instead of calling inventory, payment, shipping and notifications in the right order themselves.'),
    ('Is a service class in an LLD answer usually a facade?', 'Often: OrderService.place() coordinates several parts behind one call. Keep it thin; the rules stay in the parts.'),
))

pattern('proxy', 'Proxy', 'A stand-in with the same interface that controls access to the real object.', sections(
    ('What it is', 'A class with the real object\'s interface that decides when, or whether, to call it.'),
    ('Kinds', ['Virtual: creates the costly real object only on first use.', 'Protection: checks permissions first.', 'Caching: returns stored results.', 'Remote: hides a network call.']),
    ('Look-alikes', ['Decorator adds behaviour; Adapter changes the interface.']),
), cards_of(
    ('Proxy: name three kinds and what each controls.', 'Virtual: creates the real object on first use. Protection: checks permissions before calling. Caching: returns stored results instead of calling again.'),
    ('Proxy vs Decorator?', 'Same structure. A proxy manages access to one real object, often creating it itself; a decorator adds features and is stacked by the caller.'),
))

# ---------------------------------------------------------------- Behavioural
pattern('state', 'State', 'An object\'s behaviour changes with its state: one class per state.', sections(
    ('What it is', 'The object holds a State. Each state class implements every action as it should work in that state, and moves the object on to the next state.'),
    ('Reach for it when', ['What an action does depends on a status: vending machine, ATM, order, elevator.', 'You would otherwise switch on the status in every method.']),
    ('Look-alikes', ['Strategy is picked from outside and rarely changes; states replace each other as the object moves on.']),
), cards_of(
    ('State: what smell does it remove?', 'The same switch on a status field repeated in every method. Each state becomes a class that knows what each action means in that state.'),
    ('State: who changes the current state, the object or the state classes?', 'Usually the state classes: HasMoney.select() does its work, then sets the machine\'s state to Dispensing. Transitions live with the state that causes them.'),
    ('State: when is an enum plus a table of allowed transitions enough?', 'When states only gate which transitions are allowed and don\'t behave differently, like an order\'s status. Use State classes when behaviour differs per state.'),
))

pattern('command', 'Command', 'Wrap a request as an object so it can be queued, logged or undone.', sections(
    ('What it is', 'An object with execute(), and often undo(), holding everything needed to perform one action.'),
    ('Reach for it when', ['Undo and redo (an editor, chess).', 'Queueing or scheduling jobs.', 'Logging actions to replay them.']),
    ('Parts', ['The command; the invoker that runs it (a button, a scheduler); the receiver that does the work.']),
), cards_of(
    ('Command: how does it make undo possible?', 'Each action is an object that stores what it changed (the old value, the captured piece). Executed commands go on a stack; undo pops one and calls its undo().'),
    ('Command: where does it show up apart from undo?', 'Job queues and schedulers (a Runnable is a command), macro recording, and logs of actions you can replay.'),
))

pattern('chain-of-responsibility', 'Chain of responsibility', 'Pass a request along a chain until it is handled.', sections(
    ('What it is', 'Handlers share one interface and each knows the next. Each either handles the request, or does its part and passes the rest on.'),
    ('Reach for it when', ['Several checks run in order: authentication, then rate limiting, then validation.', 'ATM note dispensing, support escalation, log levels.']),
    ('Watch out', ['A request can fall off the end unhandled: decide what happens then.']),
), cards_of(
    ('Chain of responsibility: how does an ATM use it to pay out ₹3700?', 'Handlers for ₹2000, ₹500, ₹200 and ₹100 in a chain. Each gives as many of its notes as fit and passes the remainder on; anything left at the end means the greedy chain can\'t pay it (another mix of notes might, so backtrack if that matters).'),
    ('Chain of responsibility: why a chain instead of one method full of if-else?', 'Each handler is its own class, so handlers can be added, removed or reordered without editing the others (open/closed).'),
))

pattern('template-method', 'Template method', 'A base class fixes the steps; subclasses fill some of them in.', sections(
    ('What it is', 'A final method in the base class runs the steps in a fixed order. Some steps are abstract, or hooks with defaults, that subclasses override.'),
    ('Reach for it when', ['Several flows share one skeleton and differ in a few steps: exporting CSV vs PDF, a game loop, payment flows with shared checks.']),
    ('Look-alike', ['Strategy swaps a whole algorithm by composition; template method varies steps by inheritance.']),
), cards_of(
    ('Template method: what stays fixed and what varies?', 'The order of the steps is fixed in a final method in the base class; subclasses override individual steps and optional hooks.'),
    ('Template method vs Strategy?', 'Template method varies steps through inheritance, fixed when compiled. Strategy swaps a whole algorithm through composition, at runtime. Prefer Strategy if it must change while running.'),
))

# ---------------------------------------------------------------- Concurrency
pattern('locks', 'Locks and synchronized', 'Make check-then-act steps atomic, so threads can\'t interleave them.', sections(
    ('What it is', 'A lock (synchronized, ReentrantLock) lets one thread at a time run a critical section.'),
    ('Reach for it when', ['A check and an update must happen together: is the seat free? then book it.']),
    ('Tips', ['Lock the smallest thing that works: one floor, one show, one account.', 'Keep critical sections short: no I/O or callbacks inside.', 'Take several locks in a fixed order to avoid deadlock.', 'ReadWriteLock only when reads really don\'t change anything.']),
), cards_of(
    ('Locks: what is a check-then-act race? Give an example.', 'Two threads both see a seat as free, then both book it. The check and the update must happen as one atomic step, under a lock or with compare-and-set.'),
    ('Locks: a transfer locks two accounts. How do you avoid deadlock?', 'Always take the locks in the same order (say, by account id), so two threads can never wait on each other in a cycle.'),
    ('synchronized vs ReentrantLock?', 'synchronized is simpler and always released. ReentrantLock adds tryLock with a timeout, fairness and several conditions, but must be unlocked in a finally block.'),
))

pattern('optimistic-locking', 'Optimistic locking', 'Take no lock; check nothing changed when you write.', sections(
    ('What it is', 'Each record has a version. Read it, work, then write only if the version is unchanged, bumping it. If it changed, someone else got there first: retry or give up. In memory, compareAndSet does the same.'),
    ('Reach for it when', ['Conflicts are rare and you don\'t want to hold locks: bookings, driver assignment, stock counts.']),
    ('Versus pessimistic', ['Pessimistic locks first and makes others wait: better when conflicts are frequent.']),
), cards_of(
    ('Optimistic locking: how does the write notice a conflict?', 'UPDATE … SET …, version = version + 1 WHERE id = ? AND version = ?. If no row changed, someone else updated first: reload and retry, or report it.'),
    ('Optimistic or pessimistic locking: how do you choose?', 'Optimistic when conflicts are rare: no waiting, the odd retry. Pessimistic when conflicts are common, like a popular seat, where retries would waste work.'),
))

pattern('producer-consumer', 'Producer–consumer', 'Producers put work on a queue; consumers take it off at their own pace.', sections(
    ('What it is', 'A bounded, thread-safe queue (BlockingQueue) between threads that create work and threads that do it. put() waits when it is full; take() waits when it is empty.'),
    ('Reach for it when', ['The caller shouldn\'t wait for slow work: async logging, notifications, job workers.', 'You need to absorb bursts.']),
    ('Decide', ['What happens when the queue is full: block, drop or reject.', 'How to shut down: a poison pill, or drain and then stop.']),
), cards_of(
    ('Producer–consumer: what does the bounded queue give you?', 'It lets producers and consumers run at different speeds, and pushes back when full: producers wait or are refused instead of memory filling up.'),
    ('Producer–consumer: how do you stop the consumer threads cleanly?', 'Put one poison-pill item on the queue per consumer, or stop accepting work, drain the queue and then interrupt them.'),
    ('Producer–consumer: how would you build a blocking queue yourself?', 'One lock with two conditions, notFull and notEmpty. put waits on notFull while full, adds, and signals notEmpty; take does the reverse. Always wait inside a while loop.'),
))
