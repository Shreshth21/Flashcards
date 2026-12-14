"""Java: language basics, collections internals, generics."""
from techlib import card, sf, topic

BASICS = topic(
    'java-basics', 'Language basics', 'Java',
    'equals/hashCode, String pool, exceptions, final vs finally vs finalize.',
    'S',
    [
        ('Object contracts', [
            'equal objects must have equal hashCodes; override both or neither.',
            '== compares references; equals compares what the class says is "the same".',
        ]),
        ('Strings', [
            'String is immutable and final; literals live in the String pool and are shared.',
            'new String("a") makes a new heap object; intern() returns the pooled one.',
            'Build strings in loops with StringBuilder (not thread-safe, fast); StringBuffer is the synchronized old one.',
        ]),
        ('Exceptions', [
            'Checked (Exception, not RuntimeException): the compiler forces you to catch or declare them.',
            'Unchecked (RuntimeException, Error): programming bugs or unrecoverable failures; no forced handling.',
            'finally runs whether or not an exception is thrown; try-with-resources closes AutoCloseable resources for you.',
        ]),
        ('Classic one-liners', [
            'final: can\'t reassign / override / extend. finally: cleanup block. finalize(): deprecated GC hook, never use it.',
            'Java is always pass-by-value; for objects the value passed is the reference.',
            'Abstract class: shared state and constructors, single inheritance. Interface: a capability, many per class, default methods since Java 8.',
        ]),
    ],
    [
        ('equals / hashCode', 'Equal ⇒ same hashCode. Same hashCode does not imply equal.'),
        ('String pool', 'Literals are interned and shared; new String() is not.'),
        ('String vs StringBuilder vs StringBuffer', 'Immutable · mutable, fast · mutable, synchronized.'),
        ('Checked exception', 'Compile-time: catch or declare (IOException, SQLException).'),
        ('Unchecked exception', 'RuntimeException and Error (NPE, IllegalArgumentException, OOM).'),
        ('final / finally / finalize', 'Modifier · cleanup block · deprecated GC callback.'),
        ('try-with-resources', 'Closes AutoCloseable in reverse order; close errors become suppressed.'),
        ('Immutable class', 'final class, private final fields, no setters, defensive copies.'),
        ('Pass-by-value', 'Methods get a copy of the reference, never the variable.'),
    ],
    [
        sf('What is the equals and hashCode contract?',
             'If a.equals(b) then a.hashCode() == b.hashCode(). The reverse need not hold: different objects may share a hashCode (a collision).',
             b=['equals must be reflexive, symmetric, transitive, consistent, and x.equals(null) is false.',
                'hashCode must stay the same while the fields equals uses don\'t change.'],
             code='''
             record Point(int x, int y) {}  // records generate both for you

             // By hand:
             @Override public boolean equals(Object o) {
                 return o instanceof Point p && x == p.x && y == p.y;
             }
             @Override public int hashCode() { return Objects.hash(x, y); }
             '''),
        card('What breaks if you override equals but not hashCode?',
             'Hash-based collections. Two "equal" keys get different hashCodes, land in different buckets, so map.get(equalKey) returns null and a HashSet keeps duplicates.'),
        card('== vs equals for Strings, and what is the String pool?',
             '== checks it is the same object; equals checks the characters. String literals are interned in the pool, so two equal literals are the same object, but new String("a") is a separate heap object.',
             code='''
             String a = "hi", b = "hi", c = new String("hi");
             a == b;          // true: same pooled literal
             a == c;          // false: c is a new object
             a.equals(c);     // true
             a == c.intern(); // true
             '''),
        sf('Why is String immutable?',
             'So it can be shared safely: the pool can hand the same instance to everyone, it is thread-safe without locks, its hashCode can be cached (fast HashMap keys), and values checked for security (paths, URLs, class names) can\'t change after the check.'),
        card('String vs StringBuilder vs StringBuffer?',
             'String is immutable: every + makes a new object. StringBuilder is mutable and fast but not thread-safe. StringBuffer is the same API with synchronized methods; rarely needed today.',
             b=['Concatenation in a loop: use StringBuilder; a single expression with + is optimised by the compiler anyway.']),
        sf('Checked vs unchecked exceptions?',
             'Checked exceptions extend Exception (not RuntimeException) and must be caught or declared: recoverable conditions like IOException. Unchecked ones extend RuntimeException (or Error): bugs like NullPointerException or IllegalArgumentException, with no forced handling.',
             fu=('Why do Spring and most modern APIs prefer unchecked?', 'Checked exceptions leak through every layer\'s signature and get swallowed in empty catches. Spring wraps SQLException in its unchecked DataAccessException.')),
        card('final vs finally vs finalize?',
             'final: a variable can\'t be reassigned, a method can\'t be overridden, a class can\'t be extended. finally: a block after try that always runs for cleanup. finalize(): an Object method the GC might call before collecting; unpredictable, deprecated for removal since Java 18. Use try-with-resources or Cleaner instead.'),
        card('Does finally always run?',
             'Almost: it runs after a return, a break or an exception. It does not run if the JVM stops: System.exit(), a crash or kill, or the thread never leaves the try (infinite loop).',
             b=['A return inside finally overrides the try\'s return and swallows any exception: never do it.']),
        card('What does try-with-resources do?',
             'It closes every resource declared in the header (anything AutoCloseable) when the block ends, in reverse order, even on exceptions. If close() also throws, that exception is added as suppressed to the main one instead of hiding it.',
             code='''
             try (var in = new FileInputStream(src);
                  var out = new FileOutputStream(dst)) {
                 in.transferTo(out);
             } // out closed, then in
             '''),
        sf('How do you make a class immutable?',
             'Make the class final, fields private final, set them only in the constructor, no setters, and defensively copy mutable inputs and outputs (lists, dates, arrays).',
             code='''
             public final class Order {
                 private final List<String> items;
                 public Order(List<String> items) { this.items = List.copyOf(items); }
                 public List<String> items() { return items; } // already unmodifiable
             }
             '''),
        card('Abstract class vs interface?',
             'Use an abstract class for a base with shared state, constructors and protected helpers (single inheritance). Use an interface for a capability many unrelated classes can have; a class can implement many. Since Java 8 interfaces can have default and static methods, since Java 9 private ones, but still no instance state.'),
        card('Is Java pass-by-value or pass-by-reference?',
             'Always pass-by-value. For objects the value copied is the reference, so a method can change the object\'s fields but reassigning the parameter doesn\'t affect the caller\'s variable.'),
    ],
)

COLLECTIONS = topic(
    'java-collections', 'Collections internals', 'Java',
    'HashMap and ConcurrentHashMap inside, fail-fast vs fail-safe, Comparable vs Comparator.',
    'SF',
    [
        ('HashMap', [
            'An array of buckets; index = hash & (n - 1), where hash = h ^ (h >>> 16) spreads the high bits.',
            'Collisions chain in a linked list; since Java 8 a bucket that grows past 8 nodes becomes a red-black tree (if the table has 64+ buckets), O(log n) worst case.',
            'Default capacity 16, load factor 0.75: resize (double) when size > capacity × 0.75. One null key allowed.',
        ]),
        ('Concurrency', [
            'Hashtable and Collections.synchronizedMap lock the whole map. ConcurrentHashMap locks one bucket at a time.',
            'ConcurrentHashMap (Java 8+): CAS into an empty bucket, synchronized on the bucket\'s first node otherwise; reads take no lock. No null keys or values.',
            'Iterators: fail-fast (ArrayList, HashMap) throw ConcurrentModificationException; fail-safe/weakly consistent (CopyOnWriteArrayList, ConcurrentHashMap) don\'t.',
        ]),
        ('Lists and ordering', [
            'ArrayList: array, O(1) get, amortised O(1) add, grows by 1.5×. LinkedList: O(n) get, rarely the right choice.',
            'HashMap: no order. LinkedHashMap: insertion (or access) order. TreeMap: sorted, O(log n).',
            'Comparable = the natural order inside the class (compareTo). Comparator = any order from outside (comparing().thenComparing()).',
        ]),
    ],
    [
        ('HashMap index', 'hash ^ (hash >>> 16), then & (capacity − 1).'),
        ('Treeify', 'Bucket past 8 nodes and table ≥ 64 → red-black tree; back to a list at ≤ 6 on resize.'),
        ('Resize', 'Load factor 0.75; capacity doubles; each bucket splits into "stay" and "move by old capacity".'),
        ('Null keys', 'HashMap: one null key. Hashtable, ConcurrentHashMap: none.'),
        ('ConcurrentHashMap', 'CAS on empty bin, lock on bin head, lock-free reads.'),
        ('Fail-fast', 'modCount check → ConcurrentModificationException.'),
        ('Fail-safe', 'Snapshot (CopyOnWrite) or weakly consistent (concurrent maps).'),
        ('ArrayList growth', 'Starts empty, 10 on first add, grows ~1.5×.'),
        ('LRU cache', 'LinkedHashMap(cap, 0.75f, true) + removeEldestEntry.'),
        ('List.of vs Arrays.asList', 'Fully immutable, no nulls · fixed size, set() allowed, backed by the array.'),
    ],
    [
        card('How does HashMap put and get work?',
             'It hashes the key (h ^ h >>> 16), picks the bucket with hash & (n − 1), then walks that bucket comparing hash and equals. put replaces the value of an equal key or appends a new node; get returns the matching node\'s value or null.',
             b=['A good hashCode spreads keys across buckets; a constant hashCode turns the map into one long chain.']),
        card('How does HashMap handle collisions, and what is treeification?',
             'Keys that land in the same bucket are chained in a linked list. Since Java 8, when a bucket grows past 8 nodes (TREEIFY_THRESHOLD) and the table has at least 64 buckets, the chain becomes a red-black tree, so a worst-case lookup is O(log n) instead of O(n). A resize that shrinks a tree bucket to 6 or fewer turns it back into a list.',
             b=['With fewer than 64 buckets the map resizes instead of treeifying.'], v='Java 8', co='SFP'),
        card('What are load factor and rehashing in HashMap?',
             'Load factor (default 0.75) is how full the table may get. When size exceeds capacity × load factor, the table doubles and every entry moves; because capacity is a power of two, each node either stays at its index or moves by exactly the old capacity.',
             b=['Pre-size with new HashMap<>(expected / 0.75 + 1), or HashMap.newHashMap(n) in Java 19+, to avoid repeated resizes.']),
        card('Why should HashMap keys be immutable?',
             'If a key\'s fields change after insertion, its hashCode changes, and get() looks in a different bucket: the entry is lost (still taking memory). String, Integer and records make good keys.'),
        card('HashMap vs Hashtable vs ConcurrentHashMap?',
             'HashMap: not thread-safe, one null key and null values. Hashtable: legacy, every method synchronized on the whole table, no nulls. ConcurrentHashMap: thread-safe with fine-grained locking and lock-free reads, no nulls.',
             fu=('Why does ConcurrentHashMap forbid null?', 'get() returning null must mean "absent". With nulls allowed you\'d need containsKey + get, which is a race between threads.')),
        card('How does ConcurrentHashMap work in Java 8+?',
             'Same bucket array as HashMap. Inserting into an empty bucket is a lock-free CAS; otherwise it synchronizes only on that bucket\'s first node. Reads use volatile reads and never lock. Resizing is shared by the threads that write during it, and size() sums striped counters.',
             b=['Java 7 used 16 Segments (each a ReentrantLock); Java 8 dropped them.'], v='Java 8', co='FS'),
        card('Fail-fast vs fail-safe iterators?',
             'Fail-fast iterators (ArrayList, HashMap) check a modCount and throw ConcurrentModificationException if the collection changed structurally outside the iterator. Fail-safe ones never throw: CopyOnWriteArrayList iterates a snapshot; ConcurrentHashMap\'s iterator is weakly consistent and may or may not see later changes.'),
        card('How do you remove elements while iterating a list?',
             'Use the iterator\'s own remove(), or removeIf. Calling list.remove() inside a for-each throws ConcurrentModificationException.',
             code='''
             list.removeIf(x -> x < 0);

             for (var it = list.iterator(); it.hasNext(); ) {
                 if (it.next() < 0) it.remove();
             }
             '''),
        card('Comparable vs Comparator?',
             'Comparable is the class\'s natural order, written once inside it (compareTo). Comparator is an external order you can define many of, e.g. for classes you don\'t own or other sort keys.',
             code='''
             employees.sort(Comparator.comparing(Employee::dept)
                     .thenComparing(Employee::salary, Comparator.reverseOrder()));
             ''', v='Java 8'),
        card('ArrayList vs LinkedList?',
             'ArrayList is a resizable array: O(1) random access, cache-friendly, amortised O(1) add at the end, O(n) insert in the middle. LinkedList is a doubly linked list: O(n) get, O(1) insert only once you are at the node, more memory per element. ArrayList (or ArrayDeque for queues) wins almost always.'),
        card('How does ArrayList grow?',
             'new ArrayList<>() starts with an empty array and allocates 10 on the first add. When full, it grows to about 1.5× (old + old >> 1) and copies the elements over with Arrays.copyOf.'),
        card('How is HashSet implemented?',
             'A HashSet is a HashMap whose keys are the elements and whose values are one shared dummy object. So add, contains and remove are O(1) on average and rely on the elements\' equals and hashCode.'),
        card('HashMap vs LinkedHashMap vs TreeMap?',
             'HashMap: no order, O(1). LinkedHashMap: keeps insertion order (or access order) with a linked list through the entries, O(1). TreeMap: sorted by key (red-black tree), O(log n), plus navigation like floorKey, ceilingKey and subMap.'),
        card('Build an LRU cache with LinkedHashMap.',
             'Use access order (third constructor argument true) and override removeEldestEntry to evict when over capacity.',
             code='''
             class Lru<K, V> extends LinkedHashMap<K, V> {
                 private final int cap;
                 Lru(int cap) { super(16, 0.75f, true); this.cap = cap; }
                 @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) {
                     return size() > cap;
                 }
             }
             ''', co='SFP',
             fu=('Is it thread-safe?', 'No. Wrap it with Collections.synchronizedMap or put the get/put behind a lock; for real caches use Caffeine.')),
        card('List.of vs Arrays.asList vs Collections.unmodifiableList?',
             'List.of (Java 9+) is truly immutable and rejects nulls. Arrays.asList is a fixed-size view of the array: set() works and writes through, add/remove throw. Collections.unmodifiableList is a read-only view: changes to the original still show through.'),
        card('Collections.synchronizedList vs CopyOnWriteArrayList?',
             'synchronizedList locks every call, and you must still lock manually while iterating. CopyOnWriteArrayList copies the array on every write, so reads and iteration need no lock and never throw: great for read-mostly lists like listeners, bad for frequent writes.', co='FS'),
    ],
)

GENERICS = topic(
    'java-generics', 'Generics and type erasure', 'Java',
    'Type erasure, PECS (extends vs super), why List<Integer> isn\'t a List<Number>.',
    'S',
    [
        ('Type erasure', [
            'Generics are checked at compile time and erased at runtime: List<String> and List<Integer> are both just List.',
            'So: no new T(), no T.class, no instanceof List<String>, no primitive type arguments, no generic arrays.',
        ]),
        ('Wildcards', [
            'Generics are invariant: List<Integer> is not a List<Number>. Arrays are covariant and fail at runtime instead (ArrayStoreException).',
            'PECS: Producer extends, Consumer super. Read from ? extends T, write into ? super T.',
        ]),
    ],
    [
        ('Erasure', 'Type arguments vanish at runtime; casts are inserted by the compiler.'),
        ('? extends T', 'Read as T, can\'t add (except null).'),
        ('? super T', 'Add T, reads come back as Object.'),
        ('Invariance', 'List<Integer> is not a List<Number>; Integer[] is a Number[].'),
        ('Bridge method', 'Compiler-made method that keeps overriding working after erasure.'),
    ],
    [
        card('What is type erasure, and what can\'t you do because of it?',
             'The compiler checks generic types and then erases them to their bounds (usually Object), adding casts where needed. At runtime List<String> is just List, so you can\'t write new T(), T.class, instanceof List<String>, new T[n], or use primitives as type arguments.',
             b=['It kept Java 5 generics compatible with older bytecode.', 'Workaround for creating instances: pass a Class<T> or a Supplier<T>.']),
        card('What does PECS mean (? extends vs ? super)?',
             'Producer extends, consumer super. A parameter you only read T from should be ? extends T; one you only put T into should be ? super T.',
             code='''
             static <T> void copy(List<? super T> dst, List<? extends T> src) {
                 for (T t : src) dst.add(t);
             }
             double sum(Collection<? extends Number> nums) { ... } // reads only
             '''),
        card('Why isn\'t List<Integer> a subtype of List<Number>?',
             'If it were, you could add a Double to a list of Integers through the List<Number> reference. Generics are invariant to prevent that at compile time. Arrays are covariant (Integer[] is a Number[]), so the same mistake compiles and throws ArrayStoreException at runtime.'),
    ],
)

TOPICS = [BASICS, COLLECTIONS]
TOPICS_LATE = [GENERICS]
