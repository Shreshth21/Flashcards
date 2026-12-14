"""Spring: core, Boot, REST and web, JPA/Hibernate, transactions and AOP, security."""
from techlib import card, sf, topic

CORE = topic(
    'spring-core', 'Spring core', 'Spring',
    'IoC and DI, constructor injection, bean lifecycle and scopes, @Qualifier vs @Primary, circular dependencies.',
    'S',
    [
        ('IoC and DI', [
            'The container creates objects (beans), wires their dependencies and manages their lifecycle; your code just declares what it needs.',
            'Prefer constructor injection: final fields, required dependencies explicit, easy to unit test, no Spring needed in tests.',
        ]),
        ('Beans', [
            'Default scope is singleton (one per container). Also prototype, and web scopes request, session, application.',
            'Lifecycle: instantiate → inject → Aware callbacks → BeanPostProcessor before → @PostConstruct → BeanPostProcessor after (proxies made here) → in use → @PreDestroy.',
            'Several candidates of one type: @Primary picks the default, @Qualifier picks one by name at the injection point.',
        ]),
        ('Gotchas', [
            'A prototype injected into a singleton is created once; use ObjectProvider or @Lookup for a fresh one each time.',
            'Singleton beans are shared across threads: keep them stateless.',
            'Circular dependencies fail by default since Boot 2.6; fix the design, or @Lazy one side.',
        ]),
    ],
    [
        ('IoC', 'The container creates and wires objects, not your code.'),
        ('Constructor injection', 'Final fields, explicit deps, testable; @Autowired optional for one constructor.'),
        ('Scopes', 'singleton (default), prototype, request, session, application.'),
        ('Lifecycle hooks', '@PostConstruct / @PreDestroy; InitializingBean, DisposableBean.'),
        ('BeanPostProcessor', 'Wraps beans after init: where AOP proxies come from.'),
        ('@Primary vs @Qualifier', 'Default candidate · explicit choice (wins).'),
        ('Stereotypes', '@Component, @Service, @Repository (exception translation), @Controller.'),
        ('@Bean vs @Component', 'Factory method in @Configuration (third-party classes) · class scanning.'),
        ('Circular deps', 'Off by default (Boot 2.6+); redesign or @Lazy.'),
    ],
    [
        card('What are IoC and dependency injection?',
             'Inversion of control: the framework, not your code, creates objects and calls into them. Dependency injection is how Spring does it: a class declares what it needs (constructor parameters) and the container supplies those beans. Classes stay loosely coupled and easy to test with fakes.'),
        card('Constructor vs setter vs field injection: which and why?',
             'Constructor injection: dependencies are final and required, the object is never half-built, circular dependencies show up at startup, and tests can just call new. Setter injection only for optional dependencies. Field injection (@Autowired on a field) hides dependencies and needs reflection to test.',
             code='''
             @Service
             class PaymentService {
                 private final LedgerRepository ledger;
                 private final FraudClient fraud;

                 PaymentService(LedgerRepository ledger, FraudClient fraud) { // @Autowired not needed
                     this.ledger = ledger;
                     this.fraud = fraud;
                 }
             }
             '''),
        sf('Walk through the Spring bean lifecycle.',
             'Instantiate → inject dependencies → Aware callbacks (BeanNameAware, ApplicationContextAware) → BeanPostProcessor.postProcessBeforeInitialization → @PostConstruct, then afterPropertiesSet, then a custom init-method → postProcessAfterInitialization (AOP proxies are created here) → bean in use → on shutdown @PreDestroy, destroy(), destroy-method.',
             b=['Prototype beans are not destroyed by the container: no @PreDestroy for them.']),
        card('What bean scopes are there?',
             'singleton (default: one instance per container), prototype (a new instance every time it is requested), and in web apps request, session and application (one per ServletContext), plus websocket.'),
        card('What happens when you inject a prototype bean into a singleton?',
             'The singleton is created once, so it gets one prototype instance and keeps it forever: no new instance per use. To get a fresh one each time, inject ObjectProvider<T> and call getObject(), use a @Lookup method, or make the prototype a scoped proxy.',
             code='''
             @Service
             class ReportService {
                 private final ObjectProvider<ReportBuilder> builders; // prototype
                 ReportService(ObjectProvider<ReportBuilder> b) { this.builders = b; }
                 Report run() { return builders.getObject().build(); } // new each call
             }
             ''', fu=('And a request-scoped bean in a singleton?', '@RequestScope beans are scoped proxies by default: the singleton holds the proxy, which finds the current request\'s instance on every call.')),
        card('@Qualifier vs @Primary?',
             'With several beans of one type, @Primary marks the default to inject when nothing else is said. @Qualifier("name") at the injection point picks a specific bean and wins over @Primary.',
             code='''
             @Bean @Primary PaymentGateway razorpay() { ... }
             @Bean PaymentGateway stripe() { ... }

             CheckoutService(@Qualifier("stripe") PaymentGateway gateway) { ... }
             '''),
        sf('How does Spring handle circular dependencies?',
             'With constructor injection a cycle can\'t be built: startup fails with BeanCurrentlyInCreationException. Since Spring Boot 2.6 cycles are rejected even for field and setter injection unless spring.main.allow-circular-references=true. The right fix is the design (extract a third bean, use events); a quick fix is @Lazy on one constructor parameter, which injects a proxy.'),
        card('@Component vs @Service vs @Repository vs @Controller?',
             'All are @Component, picked up by component scanning. @Service and @Controller mainly document the layer (@Controller also marks request handlers). @Repository adds exception translation: persistence exceptions are turned into Spring\'s DataAccessException hierarchy.', co='S'),
        card('@Bean vs @Component, and what does @Configuration add?',
             '@Component goes on your own class and is found by scanning. @Bean goes on a factory method inside a @Configuration class: for third-party classes or when creation needs logic. A @Configuration class is CGLIB-proxied, so calling one @Bean method from another returns the same singleton; in a plain @Component (lite mode) it would create a new object.', co='S'),
        sf('Are Spring singleton beans thread-safe?',
             'No, Spring does nothing for thread safety. A singleton bean is shared by every request thread, so keep it stateless: only final injected dependencies and no mutable fields. Per-request data goes in method locals or request-scoped beans; shared mutable state needs concurrent structures.',
             fu=('Spring singleton vs the GoF Singleton pattern?', 'GoF: one instance per class loader, enforced by the class. Spring: one instance per container per bean definition; you can still define two beans of the same class.')),
    ],
)

BOOT = topic(
    'spring-boot', 'Spring Boot', 'Spring',
    'Auto-configuration, @SpringBootApplication, starters, profiles and configuration, Actuator.',
    'S',
    [
        ('What Boot adds', [
            'Auto-configuration: beans configured for you based on the classpath and properties, backing off when you define your own.',
            'Starters: one dependency per feature with compatible versions (spring-boot-starter-web, -data-jpa, -security).',
            'An embedded server (Tomcat by default) and an executable jar.',
        ]),
        ('Configuration', [
            'application.yml plus application-{profile}.yml; activate with spring.profiles.active.',
            'Later sources override earlier: command-line args and environment variables beat the files in the jar.',
            '@ConfigurationProperties binds a typed, validated group of settings; @Value injects one.',
        ]),
    ],
    [
        ('@SpringBootApplication', '@SpringBootConfiguration + @EnableAutoConfiguration + @ComponentScan.'),
        ('Auto-config list', 'META-INF/spring/…AutoConfiguration.imports (Boot 2.7+; spring.factories before).'),
        ('Conditions', '@ConditionalOnClass, @ConditionalOnMissingBean, @ConditionalOnProperty.'),
        ('Why did it apply?', 'Run with --debug for the conditions report.'),
        ('Exclude', '@SpringBootApplication(exclude = DataSourceAutoConfiguration.class).'),
        ('Profiles', 'application-prod.yml, spring.profiles.active=prod, @Profile("prod").'),
        ('Actuator', '/actuator/health, /metrics, /info; expose with management.endpoints.web.exposure.include.'),
    ],
    [
        card('How does Spring Boot auto-configuration work?',
             '@EnableAutoConfiguration loads the auto-configuration classes listed by every jar (in META-INF/spring/…AutoConfiguration.imports since Boot 2.7). Each is guarded by conditions: @ConditionalOnClass (is the library on the classpath?), @ConditionalOnMissingBean (did you define your own?), @ConditionalOnProperty. So adding a driver gives you a DataSource, and your own bean replaces Boot\'s.',
             b=['Run with --debug to print the conditions report: what matched and why.']),
        card('What does @SpringBootApplication do?',
             'It combines three annotations: @SpringBootConfiguration (a @Configuration), @EnableAutoConfiguration, and @ComponentScan of the class\'s package and below. Put it in the root package so scanning finds everything.'),
        card('What is a starter?',
             'A dependency bundle for one feature, such as spring-boot-starter-web (Spring MVC, Jackson, embedded Tomcat) or spring-boot-starter-data-jpa. Its versions are managed by Boot\'s dependency BOM, so they work together, and it brings in the auto-configuration that sets the feature up.'),
        card('How do profiles and externalized configuration work?',
             'Put shared settings in application.yml and overrides in application-{profile}.yml; activate with spring.profiles.active (property, env var SPRING_PROFILES_ACTIVE or command line). @Profile("prod") makes a bean exist only in that profile. Command-line args and environment variables override packaged files, so the same jar runs everywhere.'),
        card('@Value vs @ConfigurationProperties?',
             '@Value("${app.timeout}") injects one value, fine for one-offs. @ConfigurationProperties(prefix = "app.payment") binds a whole group to a typed class (or record), supports relaxed binding, lists and maps, and JSR-303 validation with @Validated.',
             code='''
             @ConfigurationProperties(prefix = "app.payment")
             @Validated
             record PaymentProps(@NotBlank String gatewayUrl, Duration timeout, int retries) {}
             '''),
        card('What is Spring Boot Actuator?',
             'Production endpoints for monitoring and management: /actuator/health (used by load balancers and Kubernetes probes), /metrics (Micrometer), /info, /env, /loggers. Only health is exposed over HTTP by default; expose others deliberately and secure them.', co='SF'),
    ],
)

REST = topic(
    'spring-rest', 'REST and web', 'Spring',
    '@RestControllerAdvice, validation, PUT vs POST vs PATCH, idempotency, status codes, pagination.',
    'SP',
    [
        ('Request flow', [
            'DispatcherServlet → HandlerMapping finds the controller method → arguments bound and validated → method runs → HttpMessageConverter (Jackson) writes JSON.',
            '@RestController = @Controller + @ResponseBody on every method.',
        ]),
        ('HTTP semantics', [
            'GET, PUT, DELETE are idempotent; POST is not; PATCH isn\'t guaranteed to be.',
            'POST creates (201 + Location), PUT replaces the whole resource, PATCH changes some fields.',
            'Non-idempotent writes (payments) take an Idempotency-Key so retries don\'t double-charge.',
        ]),
        ('Errors and input', [
            'One @RestControllerAdvice maps exceptions to status codes and a consistent error body (ProblemDetail in Spring 6).',
            '@Valid on the body triggers Bean Validation; failures raise MethodArgumentNotValidException → 400.',
            'Paginate with Pageable (page, size, sort); keyset (cursor) pagination for deep pages.',
        ]),
    ],
    [
        ('@PathVariable', 'Identifies the resource: /orders/{id}.'),
        ('@RequestParam', 'Filters and options: ?status=PAID&page=2.'),
        ('@RequestBody', 'JSON body → object via Jackson.'),
        ('200 / 201 / 204', 'OK · created (+ Location) · no content.'),
        ('400 / 401 / 403', 'Bad input · not authenticated · authenticated but not allowed.'),
        ('404 / 409 / 422', 'Not found · conflict (version, duplicate) · valid JSON but breaks rules.'),
        ('500 / 503', 'Our bug · temporarily unavailable (retry later).'),
        ('Idempotent', 'GET, PUT, DELETE (and HEAD, OPTIONS).'),
        ('Page vs Slice', 'Page runs a COUNT query; Slice only knows if there is a next.'),
    ],
    [
        card('@Controller vs @RestController?',
             '@Controller methods return view names by default (server-rendered pages). @RestController adds @ResponseBody to every method, so return values are written to the response body as JSON by a message converter.', co='S'),
        card('How do you handle exceptions globally in Spring MVC?',
             'A @RestControllerAdvice class with @ExceptionHandler methods: each maps an exception type to a status and a consistent error body, so controllers just throw. Spring 6 can return ProblemDetail (RFC 7807/9457) bodies.',
             code='''
             @RestControllerAdvice
             class ApiErrors {
                 @ExceptionHandler(OrderNotFoundException.class)
                 ProblemDetail notFound(OrderNotFoundException e) {
                     return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());
                 }

                 @ExceptionHandler(MethodArgumentNotValidException.class)
                 ProblemDetail invalid(MethodArgumentNotValidException e) {
                     var pd = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
                     pd.setProperty("errors", e.getFieldErrors().stream()
                             .map(f -> f.getField() + ": " + f.getDefaultMessage()).toList());
                     return pd;
                 }
             }
             ''', co='SFP',
             fu=('@ControllerAdvice vs @RestControllerAdvice?', 'Same thing, but @RestControllerAdvice adds @ResponseBody so handler return values become the JSON body.')),
        card('How does request validation work?',
             'Annotate the DTO with Bean Validation constraints (@NotBlank, @Positive, @Email, @Size) and put @Valid on the @RequestBody parameter. Failures throw MethodArgumentNotValidException, which becomes a 400. For @RequestParam and @PathVariable constraints, or validation groups, annotate the class with @Validated.',
             code='''
             record TransferRequest(@NotBlank String fromAccount,
                                    @NotBlank String toAccount,
                                    @Positive BigDecimal amount) {}

             @PostMapping("/transfers")
             ResponseEntity<Transfer> create(@Valid @RequestBody TransferRequest req) { ... }
             ''', co='SF'),
        card('PUT vs POST vs PATCH?',
             'POST creates a new resource (the server picks the id) or runs an action; it is not idempotent. PUT replaces the whole resource at a known URI, creating it if absent; repeating it gives the same result. PATCH applies a partial update (some fields); it may or may not be idempotent depending on the operation.', co='SFP'),
        card('What does idempotent mean for an API, and how do you make POST safe to retry?',
             'Repeating the request has the same effect as sending it once. GET, PUT and DELETE are idempotent by definition; POST is not, so a client retry after a timeout could create two payments. Fix: the client sends an Idempotency-Key header; the server stores key → result (with a unique constraint) and returns the stored result for a repeat.',
             b=['Store the key in the same transaction as the write, so a crash can\'t record one without the other.'], co='FP'),
        card('Which HTTP status codes should a REST API return?',
             '200 OK (read or update), 201 Created (with a Location header), 204 No Content (delete), 400 Bad Request (invalid input), 401 Unauthorized (not authenticated), 403 Forbidden (authenticated but not allowed), 404 Not Found, 409 Conflict (duplicate or version clash), 422 Unprocessable Entity (valid syntax, breaks business rules), 429 Too Many Requests, 500 server error, 503 Service Unavailable.', co='SFP'),
        card('How do you paginate in Spring, and what is keyset pagination?',
             'Take a Pageable parameter (?page=0&size=20&sort=createdAt,desc) and return a Page from a Spring Data repository; Page also runs a COUNT query, Slice skips it. OFFSET gets slow on deep pages and can skip or repeat rows while data changes; keyset (cursor) pagination asks for rows after the last seen key instead.',
             code='''
             @GetMapping("/orders")
             Page<OrderDto> list(@RequestParam String status, Pageable pageable) {
                 return repo.findByStatus(status, pageable).map(OrderDto::from);
             }
             // keyset: WHERE created_at < :lastSeen ORDER BY created_at DESC LIMIT 20
             ''', co='SP'),
        card('@PathVariable vs @RequestParam vs @RequestBody?',
             '@PathVariable reads a segment of the URL that identifies the resource (/orders/{id}). @RequestParam reads query parameters for filters, sorting and paging (?status=PAID). @RequestBody deserializes the JSON body into an object, for creates and updates.', co='S'),
        card('How do you return 201 Created with a Location header?',
             'Return a ResponseEntity built with created(uri).',
             code='''
             @PostMapping("/orders")
             ResponseEntity<OrderDto> create(@Valid @RequestBody NewOrder req) {
                 Order o = service.create(req);
                 URI uri = URI.create("/orders/" + o.getId());
                 return ResponseEntity.created(uri).body(OrderDto.from(o));
             }
             ''', co='S'),
        card('What happens inside Spring MVC when a request arrives?',
             'The DispatcherServlet (front controller) asks the HandlerMappings which controller method matches the path and method, then a HandlerAdapter calls it: filters and interceptors run around it, arguments are resolved, converted and validated, and the return value is written by an HttpMessageConverter (Jackson for JSON). Exceptions go to the HandlerExceptionResolvers, i.e. your @ControllerAdvice.', co='S'),
    ],
)

JPA = topic(
    'spring-jpa', 'JPA and Hibernate', 'Spring',
    'Entity states, lazy vs eager, LazyInitializationException, N+1 and its fixes, caches, dirty checking.',
    'FS',
    [
        ('Persistence context', [
            'The persistence context (first-level cache) tracks managed entities for one EntityManager / transaction.',
            'States: transient (new), managed, detached (context closed), removed.',
            'Dirty checking: changes to managed entities are flushed automatically at commit; no save() needed.',
        ]),
        ('Fetching', [
            'Defaults: @ManyToOne and @OneToOne are EAGER; @OneToMany and @ManyToMany are LAZY. Make everything LAZY and fetch per query.',
            'LazyInitializationException: touching a lazy association after the session closed.',
            'N+1: one query for the parents plus one per parent for its children. Fix with JOIN FETCH, @EntityGraph, @BatchSize or a DTO projection.',
        ]),
        ('Caching and concurrency', [
            'First-level cache: per persistence context, always on. Second-level: shared across sessions, opt-in (Ehcache, Caffeine via JCache).',
            '@Version gives optimistic locking: a stale update throws OptimisticLockException.',
        ]),
    ],
    [
        ('Entity states', 'Transient → managed (persist) → detached (close/clear) → merge back; removed.'),
        ('Fetch defaults', 'ToOne EAGER, ToMany LAZY.'),
        ('N+1 fixes', 'JOIN FETCH · @EntityGraph · @BatchSize · DTO projection.'),
        ('JOIN FETCH + paging', 'Collection fetch with pagination is applied in memory (HHH90003004 warning).'),
        ('Two List fetches', 'MultipleBagFetchException; use Set or separate queries.'),
        ('Dirty checking', 'Snapshot compare at flush; changes saved without save().'),
        ('save()', 'persist if new, else merge (returns a copy).'),
        ('getReferenceById', 'Lazy proxy, no SELECT until used (was getOne).'),
        ('open-in-view', 'On by default in Boot (with a warning); turn it off.'),
        ('mappedBy', 'Marks the inverse side; the owning side has the foreign key.'),
    ],
    [
        card('What are the JPA entity states?',
             'Transient: a new object the persistence context doesn\'t know. Managed: attached to the current persistence context, so its changes are tracked and flushed. Detached: was managed, but the context closed or it was evicted; changes are not tracked. Removed: scheduled for deletion at flush.',
             b=['persist(): transient → managed. merge(): copies a detached object\'s state onto a managed one and returns that managed copy.']),
        card('What does Spring Data\'s save() actually do?',
             'If the entity is new (null id, or null @Version) it calls persist; otherwise merge, which may first SELECT the row and returns a different, managed instance; use the return value. On an already-managed entity you don\'t need save() at all: dirty checking writes the changes at commit.'),
        card('Lazy vs eager loading, and what are the defaults?',
             'Eager loads the association with the entity; lazy loads it on first access through a proxy. Defaults: @ManyToOne and @OneToOne are EAGER, @OneToMany and @ManyToMany are LAZY. Best practice: make everything LAZY and fetch what each use case needs in its query, because eager can\'t be turned off per query.'),
        card('What causes LazyInitializationException and how do you fix it?',
             'Accessing a lazy association after the persistence context closed, e.g. in the controller or during JSON serialization after the @Transactional service returned. Fix by loading what you need inside the transaction: JOIN FETCH or @EntityGraph, or map to a DTO in the service. Not by enabling open-in-view or hibernate.enable_lazy_load_no_trans, which hide extra queries.'),
        card('What is the N+1 select problem?',
             'Loading N parents with one query and then touching a lazy collection or association on each runs N more queries: 1 + N round trips. It hides in loops and in JSON serialization. Spot it with SQL logging (spring.jpa.show-sql or a datasource proxy) or Hibernate statistics.',
             code='''
             List<Order> orders = orderRepo.findAll();         // 1 query
             orders.forEach(o -> o.getItems().size());          // +1 query per order
             ''', co='FSP'),
        card('How do you fix N+1 in Spring Data JPA?',
             'Fetch the association in the same query with JOIN FETCH or an @EntityGraph, or batch the lazy loads with @BatchSize (one IN query per batch), or select a DTO projection with just the columns you need.',
             code='''
             @Query("select distinct o from Order o join fetch o.items where o.status = :s")
             List<Order> findWithItems(@Param("s") Status s);

             @EntityGraph(attributePaths = {"items", "customer"})
             List<Order> findByStatus(Status s);

             @OneToMany(mappedBy = "order")
             @BatchSize(size = 50)
             private List<OrderItem> items;
             ''', co='FSP'),
        card('What are the pitfalls of JOIN FETCH?',
             'Fetching a collection with pagination: Hibernate can\'t limit rows in SQL, so it loads everything and pages in memory (warning HHH90003004; or an error if you enable fail_on_pagination_over_collection_fetch). Fetching two List (bag) collections at once throws MultipleBagFetchException, and even with Sets it makes a cartesian product. Page the ids first, then fetch by ids; or use @BatchSize.'),
        card('First-level vs second-level cache in Hibernate?',
             'First-level: the persistence context itself, one per EntityManager or transaction, always on; the same id returns the same object and repeated finds don\'t hit the DB. Second-level: shared across sessions and the whole app, opt-in per entity (@Cacheable plus a provider like Ehcache or Caffeine), best for read-mostly reference data. There is also a separate query cache.'),
        card('What is dirty checking?',
             'Hibernate keeps a snapshot of each managed entity when it loads it. At flush (before commit or before a query that needs fresh data) it compares the entity with the snapshot and issues UPDATEs for changed ones. So inside a transaction, setting a field is enough; calling save() is unnecessary.',
             code='''
             @Transactional
             public void rename(Long id, String name) {
                 Customer c = repo.findById(id).orElseThrow();
                 c.setName(name);  // UPDATE runs at commit
             }
             '''),
        card('findById vs getReferenceById?',
             'findById runs a SELECT (or hits the first-level cache) and returns Optional.empty if there is no row. getReferenceById (formerly getOne) returns an uninitialized proxy without querying, which is ideal for setting a foreign key (order.setCustomer(ref)); it throws EntityNotFoundException only when the proxy is first used and the row doesn\'t exist.'),
        card('How does optimistic locking with @Version work?',
             'Add a @Version column. Every UPDATE includes "WHERE id = ? AND version = ?" and increments the version. If someone else updated the row first, zero rows match and Hibernate throws OptimisticLockException (Spring: ObjectOptimisticLockingFailureException); you retry or return 409.',
             code='''
             @Entity
             class Account {
                 @Id Long id;
                 BigDecimal balance;
                 @Version long version;
             }
             ''', co='F'),
        card('What are the owning side and mappedBy in a bidirectional relationship?',
             'The owning side holds the foreign key and is the one JPA reads when writing: in @OneToMany/@ManyToOne that is the @ManyToOne side. The other side says mappedBy = "field" and is ignored for writes, so set both sides in code (helper methods like addItem) or the relationship won\'t be saved.',
             code='''
             @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
             private List<OrderItem> items = new ArrayList<>();

             void addItem(OrderItem i) { items.add(i); i.setOrder(this); }
             '''),
    ],
)

TX = topic(
    'spring-transactions', 'Transactions and AOP', 'Spring',
    'Proxy-based @Transactional, JDK vs CGLIB, self-invocation, propagation, rollback rules, readOnly.',
    'F',
    [
        ('How @Transactional works', [
            'Spring wraps the bean in a proxy; the proxy\'s TransactionInterceptor begins, commits or rolls back around the call through a PlatformTransactionManager.',
            'Only calls that go through the proxy are transactional: this.otherMethod() inside the class skips it (self-invocation).',
            'Proxies: JDK dynamic proxy (interfaces) or CGLIB subclass; Boot uses CGLIB by default. private and final methods can\'t be intercepted.',
        ]),
        ('Rules to know', [
            'Rollback by default only on RuntimeException and Error; checked exceptions commit unless rollbackFor says otherwise.',
            'REQUIRED (default) joins the caller\'s transaction; REQUIRES_NEW suspends it and runs its own.',
            'An inner REQUIRED method that throws marks the shared transaction rollback-only: catching it outside still ends in UnexpectedRollbackException.',
            'readOnly = true: Hibernate skips dirty checking and flushes; can route to a replica.',
        ]),
        ('AOP', [
            'Aspect = advice (what) + pointcut (where). Join points in Spring AOP are method executions on beans.',
            'Advice: @Before, @AfterReturning, @AfterThrowing, @After, @Around (wraps the call, can change it).',
        ]),
    ],
    [
        ('Proxy', 'Interceptor around public calls from outside the bean.'),
        ('JDK vs CGLIB', 'Interface-based · subclass-based (Boot default).'),
        ('Self-invocation', 'this.method() bypasses the proxy: no transaction, no @Async, no @Cacheable.'),
        ('REQUIRED', 'Join or create (default).'),
        ('REQUIRES_NEW', 'Suspend the outer, own commit (audit logs).'),
        ('NESTED', 'Savepoint inside the outer (JDBC only).'),
        ('MANDATORY / NEVER', 'Must have one · must not.'),
        ('Rollback', 'Unchecked and Error by default; rollbackFor = Exception.class for checked.'),
        ('readOnly', 'Flush mode MANUAL, no dirty checking, read-only connection hint.'),
        ('@Around', 'ProceedingJoinPoint.proceed() runs the real method.'),
    ],
    [
        card('How does @Transactional work under the hood?',
             'At startup a BeanPostProcessor wraps beans that have @Transactional methods in a proxy. A call through the proxy hits TransactionInterceptor, which asks the PlatformTransactionManager (e.g. JpaTransactionManager) to begin or join a transaction, binds it to the thread, calls your method, then commits, or rolls back on a qualifying exception.', co='FS'),
        card('JDK dynamic proxy vs CGLIB proxy?',
             'A JDK proxy implements the bean\'s interfaces, so you can only inject it by interface. CGLIB creates a subclass at runtime, so it works without interfaces but can\'t override final methods or final classes. Spring Boot defaults to CGLIB (proxyTargetClass = true).'),
        card('Why doesn\'t @Transactional work when a method calls another method in the same class?',
             'Self-invocation: this.save() calls the real object, not the proxy, so the interceptor never runs and the annotation on save() is ignored. Fix: move the method to another bean (cleanest), inject the bean\'s own proxy (@Lazy self-injection), or use TransactionTemplate for programmatic control.',
             code='''
             @Service
             class OrderService {
                 public void placeAll(List<Order> orders) {
                     orders.forEach(this::place);  // no new transaction per order!
                 }
                 @Transactional(propagation = Propagation.REQUIRES_NEW)
                 public void place(Order o) { ... }
             }
             ''', co='FSP'),
        card('Which methods can @Transactional apply to?',
             'Methods called through the proxy from outside the bean: public ones, and since Spring 6 also protected and package-private methods on class-based (CGLIB) proxies. Never private, final or static methods, and never a call from inside the same object.'),
        card('Propagation: REQUIRED vs REQUIRES_NEW (and the others)?',
             'REQUIRED (default): join the current transaction or start one. REQUIRES_NEW: suspend the current one and run in a new, independent transaction that commits or rolls back on its own, e.g. an audit log that must survive the caller\'s rollback. Others: NESTED (a savepoint in the outer), MANDATORY (fail if none), SUPPORTS, NOT_SUPPORTED, NEVER.',
             b=['REQUIRES_NEW takes a second connection while the first is held: watch the pool size.']),
        card('Which exceptions trigger a rollback by default?',
             'Only unchecked ones (RuntimeException) and Errors. A checked exception commits the transaction. Use @Transactional(rollbackFor = Exception.class) to roll back on checked exceptions too, or noRollbackFor to keep committing for certain runtime ones.',
             code='''
             @Transactional(rollbackFor = Exception.class)
             public void transfer(...) throws InsufficientFundsException { ... }
             ''', co='FS'),
        card('What is UnexpectedRollbackException?',
             'An outer @Transactional method calls an inner REQUIRED method that throws a runtime exception; the inner proxy marks the shared transaction rollback-only. The outer method catches the exception and carries on, but at commit Spring finds the rollback-only flag, rolls back and throws UnexpectedRollbackException. If the inner work may fail independently, give it REQUIRES_NEW (or NESTED).'),
        card('What does @Transactional(readOnly = true) do?',
             'It hints that nothing will be written. With Hibernate the session flush mode becomes MANUAL and dirty checking snapshots are skipped, saving memory and CPU on big reads; the JDBC connection is set read-only, which some drivers and routing data sources use to send queries to a replica. It does not by itself stop a native UPDATE.', co='FP'),
        card('What are the AOP terms: aspect, advice, pointcut, join point?',
             'Join point: a point in execution where an aspect can run (in Spring AOP, a method call on a bean). Pointcut: an expression selecting join points (execution(* com.app.service.*.*(..)) or @annotation(Audited)). Advice: the code to run there and when (@Before, @AfterReturning, @AfterThrowing, @After, @Around). Aspect: a class bundling pointcuts and advice. Spring AOP weaves it all through proxies.', co='FS'),
        card('Write an @Around advice that logs how long service methods take.',
             'An @Around advice gets a ProceedingJoinPoint; call proceed() to run the real method, and time around it.',
             code='''
             @Aspect
             @Component
             class Timing {
                 @Around("execution(* com.app.service..*(..))")
                 Object time(ProceedingJoinPoint pjp) throws Throwable {
                     long start = System.nanoTime();
                     try {
                         return pjp.proceed();
                     } finally {
                         log.info("{} took {} ms", pjp.getSignature().toShortString(),
                                 (System.nanoTime() - start) / 1_000_000);
                     }
                 }
             }
             ''', co='S'),
    ],
)

SECURITY = topic(
    'spring-security', 'Spring Security', 'Spring',
    'The filter chain, JWT flow, BCrypt, authentication vs authorization, CORS vs CSRF.',
    'SF',
    [
        ('Architecture', [
            'A servlet filter (DelegatingFilterProxy → FilterChainProxy) runs a SecurityFilterChain of filters before your controllers.',
            'Authentication: who you are (AuthenticationManager, UserDetailsService, PasswordEncoder). Authorization: what you may do (authorizeHttpRequests, @PreAuthorize).',
            'The result lives in the SecurityContext (per thread / request).',
        ]),
        ('Tokens and passwords', [
            'JWT: signed claims (sub, roles, exp); the server verifies the signature, no session lookup. Short-lived access token + refresh token.',
            'Hash passwords with BCrypt (salted, slow, cost factor); never encrypt or plain-hash them.',
        ]),
        ('Browser rules', [
            'CORS: the browser\'s rule for cross-origin reads; the server opts origins in with headers.',
            'CSRF: forged requests riding on cookies; needed for cookie sessions, usually disabled for stateless bearer-token APIs.',
        ]),
    ],
    [
        ('Config', 'A SecurityFilterChain @Bean (WebSecurityConfigurerAdapter is gone in Security 6).'),
        ('401 vs 403', 'Not authenticated · authenticated but not allowed.'),
        ('JWT parts', 'header.payload.signature, Base64URL; signed, not encrypted.'),
        ('JWT revocation', 'Short expiry, refresh tokens, a deny-list for logouts.'),
        ('BCrypt', 'Random salt + work factor (default 10); built-in salt in the hash.'),
        ('CORS', 'Access-Control-Allow-Origin; preflight OPTIONS for non-simple requests.'),
        ('CSRF', 'Synchronizer token or SameSite cookies; off for stateless JWT APIs.'),
        ('Method security', '@EnableMethodSecurity + @PreAuthorize("hasRole(\'ADMIN\')").'),
    ],
    [
        card('How does the Spring Security filter chain work?',
             'A DelegatingFilterProxy registered with the servlet container hands requests to FilterChainProxy, which picks the matching SecurityFilterChain and runs its filters in order: CORS, CSRF, authentication (form, basic, bearer token), exception translation, then authorization. Since Spring Security 6 you configure it with a SecurityFilterChain bean.',
             code='''
             @Bean
             SecurityFilterChain api(HttpSecurity http) throws Exception {
                 return http
                     .csrf(csrf -> csrf.disable())
                     .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                     .authorizeHttpRequests(a -> a
                         .requestMatchers("/auth/**").permitAll()
                         .requestMatchers("/admin/**").hasRole("ADMIN")
                         .anyRequest().authenticated())
                     .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
                     .build();
             }
             '''),
        card('Authentication vs authorization (and 401 vs 403)?',
             'Authentication proves who you are (password, token); failing it returns 401 Unauthorized. Authorization decides what an authenticated user may do (roles, ownership); failing it returns 403 Forbidden.'),
        card('Walk through a JWT authentication flow.',
             'The user logs in with credentials; the server checks them and returns a signed JWT (claims such as sub, roles, exp). The client sends it as Authorization: Bearer <token> on each request. A filter verifies the signature and expiry, builds an Authentication and puts it in the SecurityContext; no server-side session is needed.',
             b=['A JWT is signed, not encrypted: never put secrets in it.',
                'You can\'t revoke one before it expires, so keep access tokens short (minutes) with a refresh token, and keep a deny-list if you need instant logout.'],
             co='SFP'),
        card('How should passwords be stored? Why BCrypt?',
             'Never in plain text, encrypted, or with a fast hash like SHA-256. Use a slow, salted password hash: BCrypt (or Argon2, PBKDF2). The random salt defeats rainbow tables, and the work factor makes brute force expensive and can be raised over time. In Spring: BCryptPasswordEncoder or the DelegatingPasswordEncoder, which records the algorithm in the hash ({bcrypt}…).'),
        card('CORS vs CSRF?',
             'CORS is a browser rule about which other origins may read your responses; the server allows them with Access-Control-Allow-* headers (with a preflight OPTIONS for non-simple requests). It is not a security control for the server. CSRF is an attack: another site makes the victim\'s browser send a request that carries the victim\'s cookies. Defend with CSRF tokens or SameSite cookies; stateless APIs authenticated by a bearer header aren\'t exposed, so CSRF protection is usually disabled there.'),
        card('How do you secure individual methods?',
             'Enable method security with @EnableMethodSecurity, then annotate service methods with @PreAuthorize expressions: roles, authorities or checks on arguments, such as only the account owner.',
             code='''
             @PreAuthorize("hasRole('ADMIN') or #accountId == authentication.name")
             public Statement statement(String accountId) { ... }
             ''', co='SF'),
    ],
)

TOPICS = [CORE, BOOT, REST, JPA, TX, SECURITY]
