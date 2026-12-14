"""Java: streams and functional style, JVM and GC, modern Java (9–21)."""
from techlib import card, sf, topic

STREAMS = topic(
    'java-streams', 'Streams and functional', 'Java',
    'Lambdas, map vs flatMap, collectors, Optional, and the classic stream coding questions.',
    'S',
    [
        ('How streams work', [
            'source → intermediate ops (lazy: filter, map, sorted) → one terminal op (collect, reduce, forEach) that runs the pipeline.',
            'Nothing runs until the terminal op; elements flow one at a time and short-circuit ops (findFirst, anyMatch, limit) stop early.',
            'A stream can be consumed once. It never changes its source.',
        ]),
        ('Functional pieces', [
            'Function<T,R>, Predicate<T>, Supplier<T>, Consumer<T>, BiFunction, UnaryOperator; any single-abstract-method interface takes a lambda.',
            'Lambdas capture only effectively final locals.',
            'Method references: static (Integer::parseInt), bound (str::length), unbound (String::length), constructor (ArrayList::new).',
        ]),
        ('Collectors to know cold', [
            'groupingBy(key, counting() | averagingDouble | mapping | maxBy), partitioningBy(predicate).',
            'toMap(key, value, merge): without a merge function duplicate keys throw IllegalStateException.',
            'joining(", "), toList() (Java 16+, unmodifiable), Collectors.toSet().',
        ]),
        ('Optional', [
            'A return type for "maybe no result". Use map/filter/orElse/orElseThrow; avoid get().',
            'orElse(x) always evaluates x; orElseGet(supplier) only when empty.',
            'Not for fields, parameters or collections.',
        ]),
    ],
    [
        ('map vs flatMap', 'One-to-one · one-to-many, flattened.'),
        ('Lazy', 'Intermediate ops run only when a terminal op pulls.'),
        ('Frequency', 'groupingBy(Function.identity(), counting()).'),
        ('Second highest', 'distinct().sorted(reverseOrder()).skip(1).findFirst().'),
        ('First non-repeated', 'groupingBy(identity(), LinkedHashMap::new, counting()), first with count 1.'),
        ('toMap duplicates', 'Pass a merge function, e.g. (a, b) -> a.'),
        ('reduce vs collect', 'Combine immutable values · fill a mutable container.'),
        ('orElse vs orElseGet', 'Eager · lazy.'),
        ('Parallel streams', 'Only for big, CPU-bound, stateless work; common ForkJoinPool.'),
        ('Stream.toList()', 'Java 16+; unmodifiable list.'),
    ],
    [
        card('Intermediate vs terminal operations, and what does "lazy" mean?',
             'Intermediate ops (filter, map, sorted, distinct) return a new stream and do nothing yet. The terminal op (collect, forEach, reduce, count, findFirst) triggers the pipeline, pulling elements through one at a time, so short-circuiting ops can stop early.', v='Java 8'),
        card('map vs flatMap?',
             'map turns each element into exactly one element. flatMap turns each element into a stream and flattens them into one stream.',
             code='''
             List<List<String>> nested = ...;
             List<String> flat = nested.stream().flatMap(List::stream).toList();
             ''', v='Java 8'),
        sf('Find the second-highest salary with streams.',
             'Distinct, sort descending, skip one, take the first. Distinct matters: with two top earners the answer is the next lower salary.',
             code='''
             Optional<Integer> second = salaries.stream()
                     .distinct()
                     .sorted(Comparator.reverseOrder())
                     .skip(1)
                     .findFirst();

             // From employees:
             employees.stream().map(Employee::salary).distinct()
                     .sorted(Comparator.reverseOrder()).skip(1).findFirst();
             ''', v='Java 8'),
        sf('Count the frequency of each word (or character) with streams.',
             'groupingBy the element itself with counting().',
             code='''
             Map<String, Long> freq = Arrays.stream(text.split("\\\\s+"))
                     .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));

             Map<Character, Long> chars = text.chars().mapToObj(c -> (char) c)
                     .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));
             ''', v='Java 8'),
        sf('Find the first non-repeated character with streams.',
             'Count characters into a LinkedHashMap (keeps first-seen order), then take the first with count 1.',
             code='''
             Optional<Character> first = s.chars().mapToObj(c -> (char) c)
                     .collect(Collectors.groupingBy(Function.identity(),
                             LinkedHashMap::new, Collectors.counting()))
                     .entrySet().stream()
                     .filter(e -> e.getValue() == 1)
                     .map(Map.Entry::getKey)
                     .findFirst();
             ''', v='Java 8'),
        card('How should Optional be used?',
             'As a return type when a result may be missing. Chain map, filter, orElse, orElseGet or orElseThrow instead of isPresent() + get(). Don\'t use it for fields, method parameters or inside collections, and never return null from a method that returns Optional.',
             code='''
             String city = userRepo.findById(id)
                     .map(User::address)
                     .map(Address::city)
                     .orElse("Unknown");
             ''', v='Java 8',
             fu=('orElse vs orElseGet?', 'orElse(expr) evaluates expr even when a value is present; orElseGet(() -> expr) only calls it when empty. Use orElseGet for anything costly.')),
        card('What is a functional interface? Name the main ones.',
             'An interface with exactly one abstract method, so a lambda or method reference can implement it (@FunctionalInterface makes the compiler check). Main ones: Function<T,R> (T → R), Predicate<T> (T → boolean), Supplier<T> (() → T), Consumer<T> (T → void), BiFunction<T,U,R>, UnaryOperator<T>, BinaryOperator<T>.', v='Java 8'),
        card('What kinds of method references are there?',
             'Static (Integer::parseInt), an instance method of a particular object (System.out::println), an instance method of an arbitrary object of a type (String::toUpperCase, the object is the first argument), and constructor (ArrayList::new).', v='Java 8'),
        card('When should you use parallel streams?',
             'Rarely: only for large, CPU-bound, stateless work on a splittable source (arrays, ArrayList), measured first. They run on the shared common ForkJoinPool, so blocking I/O there starves everything else, and ordering ops (findFirst, sorted, limit) cost extra.',
             b=['findAny is cheaper than findFirst in parallel because it doesn\'t need encounter order.'], v='Java 8'),
        card('reduce vs collect?',
             'reduce combines elements into one immutable value with an associative function (sum, max). collect does a mutable reduction into a container (list, map, StringBuilder) through a Collector. Building a list with reduce creates a new list per element.',
             code='''
             int total = nums.stream().reduce(0, Integer::sum);
             String csv = names.stream().collect(Collectors.joining(", "));
             ''', v='Java 8'),
        card('What happens with duplicate keys in Collectors.toMap?',
             'It throws IllegalStateException: Duplicate key. Pass a merge function as the third argument (and a map supplier as the fourth if you need an order).',
             code='''
             Map<String, Employee> topByDept = employees.stream().collect(Collectors.toMap(
                     Employee::dept, e -> e,
                     BinaryOperator.maxBy(Comparator.comparing(Employee::salary))));
             ''', v='Java 8'),
        card('groupingBy vs partitioningBy?',
             'groupingBy splits by any key into as many groups as there are keys. partitioningBy splits by a predicate into exactly two groups, true and false, both always present.', v='Java 8'),
        sf('Group employees by department with the average and highest salary.',
             'groupingBy with a downstream collector.',
             code='''
             Map<String, Double> avg = employees.stream().collect(
                     Collectors.groupingBy(Employee::dept, Collectors.averagingDouble(Employee::salary)));

             Map<String, Optional<Employee>> top = employees.stream().collect(
                     Collectors.groupingBy(Employee::dept,
                             Collectors.maxBy(Comparator.comparingDouble(Employee::salary))));
             ''', v='Java 8'),
        card('Find the duplicate elements in a list with streams.',
             'Keep the ones a Set has already seen, or count and filter counts above one.',
             code='''
             Set<Integer> seen = new HashSet<>();
             Set<Integer> dups = list.stream().filter(x -> !seen.add(x)).collect(Collectors.toSet());

             // Or, without side effects:
             list.stream().collect(Collectors.groupingBy(Function.identity(), Collectors.counting()))
                 .entrySet().stream().filter(e -> e.getValue() > 1).map(Map.Entry::getKey).toList();
             ''', v='Java 8'),
        card('Can you reuse a stream? How is a stream different from a collection?',
             'No: after a terminal op the stream is consumed and using it again throws IllegalStateException. A collection stores data you can iterate many times; a stream is a one-shot pipeline of computations over a source, which can even be infinite (Stream.iterate, generate).', v='Java 8'),
        card('Why must variables used in a lambda be effectively final?',
             'A lambda captures a copy of a local variable\'s value, and it may run later or on another thread. Allowing changes would make the copy and the variable disagree, so the compiler requires locals that are never reassigned. Fields have no such rule.', v='Java 8'),
    ],
)

JVM = topic(
    'java-jvm', 'JVM and GC', 'Java',
    'Memory areas, class loading, how GC works, G1 vs ZGC, OOM and memory leaks.',
    'F',
    [
        ('Memory areas', [
            'Heap (shared): objects; split into young (Eden + survivors) and old generations.',
            'Metaspace (native memory, Java 8+; replaced PermGen): class metadata.',
            'Per thread: stack (frames, locals, references) and program counter.',
        ]),
        ('Class loading', [
            'Bootstrap → Platform (Java 9+, was Extension) → Application class loader.',
            'Parent delegation: ask the parent first, so core classes can\'t be replaced.',
            'Load → link (verify, prepare, resolve) → initialize (static blocks) on first active use.',
        ]),
        ('Garbage collection', [
            'Reachability from GC roots (stack locals, static fields, JNI, active threads), not reference counting.',
            'Most objects die young: minor GCs clean Eden cheaply; survivors are promoted to old gen.',
            'G1 (default since Java 9): regions, pause-time goal (200 ms default). ZGC: almost all work concurrent, sub-millisecond pauses; generational ZGC in Java 21.',
        ]),
        ('When memory goes wrong', [
            'Leaks: static collections, caches with no eviction, ThreadLocals in pools, unremoved listeners, unclosed resources.',
            'OOM kinds: Java heap space, Metaspace, GC overhead limit exceeded, unable to create native thread.',
            'Debug: -XX:+HeapDumpOnOutOfMemoryError, jcmd GC.heap_dump, Eclipse MAT dominator tree.',
        ]),
    ],
    [
        ('Heap', 'Objects; young (Eden, S0, S1) + old.'),
        ('Stack', 'Per thread; StackOverflowError on deep recursion.'),
        ('Metaspace', 'Class metadata in native memory (Java 8+).'),
        ('Class loaders', 'Bootstrap → Platform → Application, parent first.'),
        ('GC roots', 'Thread stacks, statics, JNI refs.'),
        ('G1', 'Default; regions; -XX:MaxGCPauseMillis=200.'),
        ('ZGC', '-XX:+UseZGC; sub-ms pauses; generational from Java 21.'),
        ('-Xms / -Xmx', 'Initial / max heap; often set equal in containers.'),
        ('Reference types', 'Strong · Soft (cleared under memory pressure) · Weak (next GC) · Phantom.'),
    ],
    [
        card('What are the JVM memory areas?',
             'Heap: all objects, shared by threads, managed by the GC (young and old generations). Metaspace: class metadata, in native memory since Java 8 (PermGen is gone). Per thread: the stack (a frame per call with locals and references) and the program counter. Plus the code cache for JIT-compiled code.', v='Java 8'),
        card('Stack vs heap, and StackOverflowError vs OutOfMemoryError?',
             'The stack is per thread and holds method frames, primitives and references; it is freed when methods return. The heap holds objects and is cleaned by the GC. StackOverflowError: the call stack is too deep (usually unbounded recursion). OutOfMemoryError: the heap (or Metaspace, or native threads) is exhausted.', co='FS'),
        card('How does class loading work?',
             'Three built-in loaders: Bootstrap (core java.*), Platform (Java 9+, formerly Extension) and Application (your classpath). Each asks its parent first (parent delegation), so java.lang.String always comes from Bootstrap. A class is loaded, linked (verified, static fields given defaults, references resolved) and initialized (static initializers run) on first active use.', co='FS'),
        card('How does generational garbage collection work?',
             'The GC marks everything reachable from GC roots (thread stacks, static fields, JNI handles); the rest is garbage. New objects go to Eden; a minor GC copies the survivors to a survivor space and, after enough GCs, promotes them to the old generation. Old gen is collected less often by a major or mixed collection, with marking, sweeping and compaction.',
             b=['It works because most objects die young, so minor GCs are cheap.']),
        card('G1 vs ZGC?',
             'G1 (default since Java 9) splits the heap into regions, collects the ones with the most garbage first and aims for a pause goal (200 ms by default): a balanced default. ZGC does marking, relocation and compaction concurrently with the app, keeping pauses under a millisecond even on huge heaps, for a bit more CPU. Generational ZGC arrived in Java 21.',
             b=['Pick G1 unless latency spikes matter (trading, payments APIs); then try ZGC.'], v='Java 21', co='FP'),
        card('What causes memory leaks in Java?',
             'Objects that are still reachable but no longer needed: static maps or caches that only grow, ThreadLocals not removed in pooled threads, listeners or callbacks never unregistered, unclosed streams and connections, mutable keys lost in a HashMap, and inner classes holding a reference to a big outer object.'),
        card('How do you investigate an OutOfMemoryError?',
             'Read which kind it is (Java heap space, Metaspace, GC overhead limit exceeded, unable to create native thread). Run with -XX:+HeapDumpOnOutOfMemoryError (or take one with jcmd <pid> GC.heap_dump), open it in Eclipse MAT and look at the dominator tree for what holds the memory. Watch GC logs (-Xlog:gc) or jstat for a heap that never drops after full GCs.'),
        card('Strong, soft, weak and phantom references?',
             'Strong: normal references, never collected while reachable. Soft: cleared only when memory runs low (memory-sensitive caches). Weak: cleared at the next GC once only weakly reachable (WeakHashMap keys, canonicalising maps). Phantom: get() always returns null; it is enqueued once the object is unreachable, to run cleanup (what Cleaner uses).'),
    ],
)

MODERN = topic(
    'java-modern', 'Modern Java (9–21)', 'Java',
    'var, records, sealed types, pattern matching switch, text blocks, virtual threads, sequenced collections.',
    'P',
    [
        ('What arrived when (final releases)', [
            'var: Java 10. Switch expressions: 14. Text blocks: 15. Records and instanceof patterns: 16. Sealed classes: 17.',
            'Java 21 (LTS): pattern matching for switch, record patterns, virtual threads, sequenced collections, generational ZGC.',
            'LTS releases: 8, 11, 17, 21, 25.',
        ]),
        ('Data and types', [
            'Records: immutable data carriers with generated constructor, accessors, equals, hashCode, toString.',
            'Sealed interfaces list their implementations, so a switch over them can be exhaustive without default.',
        ]),
        ('Virtual threads', [
            'Cheap JVM-managed threads mounted on a few carrier threads; blocking I/O unmounts them.',
            'Great for thread-per-request I/O code. Not for CPU-bound work, not to be pooled.',
            'Java 21 pins the carrier when blocking inside synchronized or native code; use ReentrantLock there (fixed for synchronized in Java 24).',
        ]),
    ],
    [
        ('var', 'Java 10; locals only, needs an initializer.'),
        ('Text blocks', 'Java 15; """ … """, strips common indentation.'),
        ('Records', 'Java 16; final, private final fields, compact constructor for validation.'),
        ('Sealed', 'Java 17; permits A, B; subclasses are final, sealed or non-sealed.'),
        ('Pattern switch', 'Java 21; case Circle c, record patterns, when guards, case null.'),
        ('Virtual threads', 'Java 21; Executors.newVirtualThreadPerTaskExecutor().'),
        ('Pinning', 'synchronized / native blocking holds the carrier (Java 21–23).'),
        ('Sequenced collections', 'Java 21; getFirst, getLast, reversed, addFirst.'),
    ],
    [
        card('What does var do, and where can\'t you use it?',
             'Local-variable type inference (Java 10): the compiler infers the static type from the initializer; it is still strongly typed. Only for locals with an initializer, for-loop variables and lambda parameters (Java 11), not fields, method parameters or return types, and not with null or a bare lambda.',
             code='''
             var orders = new ArrayList<Order>();   // ArrayList<Order>
             for (var e : map.entrySet()) { ... }
             var x = null;                          // does not compile
             ''', v='Java 17+', co='PS'),
        card('What is a record?',
             'A final class for immutable data (final in Java 16): you declare the components and get private final fields, a canonical constructor, accessors (name(), not getName()), equals, hashCode and toString. Validate in a compact constructor. Immutability is shallow: a List component can still be mutated unless you copy it.',
             code='''
             record Money(BigDecimal amount, String currency) {
                 Money {
                     if (amount.signum() < 0) throw new IllegalArgumentException("negative");
                     Objects.requireNonNull(currency);
                 }
             }
             ''', v='Java 17+', co='PFS',
             fu=('Can a record be a JPA entity?', 'No: entities need a no-arg constructor, mutable state and proxies. Records are great for DTOs and projections.')),
        card('What are sealed classes and why use them?',
             'A sealed class or interface lists exactly which classes may extend it (final in Java 17). Each permitted subclass must be final, sealed or non-sealed. It models a closed set of cases, and the compiler can then check that a switch covers them all.',
             code='''
             sealed interface Payment permits Card, Upi, NetBanking {}
             record Card(String last4) implements Payment {}
             record Upi(String vpa) implements Payment {}
             final class NetBanking implements Payment {}
             ''', v='Java 17+'),
        card('What does pattern matching for switch (Java 21) give you?',
             'A switch can test types and deconstruct records, with when guards and case null, and as an expression it must be exhaustive. Over a sealed type no default is needed. instanceof patterns (if (o instanceof String s)) came in Java 16, switch expressions with -> and yield in Java 14.',
             code='''
             String describe(Payment p) {
                 return switch (p) {
                     case Card c when c.last4().startsWith("4") -> "Visa";
                     case Card c -> "Card " + c.last4();
                     case Upi(String vpa) -> "UPI " + vpa;   // record pattern
                     case NetBanking n -> "Net banking";
                 };                                          // exhaustive: no default
             }
             ''', v='Java 21'),
        card('What are text blocks?',
             'Multi-line string literals between """ delimiters (final in Java 15). Common leading indentation is stripped, line breaks are kept, and quotes need no escaping: handy for JSON, SQL and HTML in code and tests. formatted() fills placeholders.',
             code='''
             String sql = """
                     SELECT id, name
                     FROM users
                     WHERE status = '%s'
                     """.formatted(status);
             ''', v='Java 17+', co='PS'),
        card('What are virtual threads?',
             'Lightweight threads managed by the JVM (final in Java 21). Millions can exist; they run on a small pool of carrier (platform) threads, and when one blocks on I/O it unmounts and frees the carrier. So simple blocking, thread-per-request code scales like async code.',
             code='''
             try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
                 for (var id : ids) exec.submit(() -> fetch(id));
             } // waits for all

             Thread.startVirtualThread(() -> handle(request));
             // Spring Boot 3.2+: spring.threads.virtual.enabled=true
             ''', v='Java 21', co='PF'),
        card('When should you NOT use virtual threads, and what is pinning?',
             'They don\'t make CPU-bound work faster, so use a platform pool sized to cores there. Don\'t pool them (create one per task) and limit access to scarce resources with a Semaphore, not a small pool. Pinning: in Java 21 a virtual thread that blocks inside a synchronized block or a native call keeps its carrier, so a few of them can stall everything; use ReentrantLock around blocking code.',
             b=['Java 24 (JEP 491) removed pinning for synchronized; native frames still pin.', 'Heavy ThreadLocal use gets costly with millions of threads.', 'Spot pinning with -Djdk.tracePinnedThreads=full (Java 21) or JFR events.'], v='Java 21', co='PF'),
        card('What are sequenced collections?',
             'Java 21 interfaces for collections with a defined order: SequencedCollection adds getFirst, getLast, addFirst, addLast, removeFirst, removeLast and reversed(); SequencedMap adds firstEntry, lastEntry, pollFirstEntry and reversed(). List, Deque, LinkedHashSet, SortedSet, LinkedHashMap and SortedMap implement them.',
             code='''
             list.getLast();              // was list.get(list.size() - 1)
             linkedHashSet.reversed();    // a reversed view
             linkedHashMap.firstEntry();
             ''', v='Java 21'),
    ],
)

TOPICS = [STREAMS, JVM, MODERN]
