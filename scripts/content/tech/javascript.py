"""JavaScript and TypeScript: the language questions full-stack rounds open with. Checked against MDN and the TypeScript handbook."""
from techlib import card, topic

CORE = topic(
    'js-core', 'Scope, closures and this', 'JavaScript',
    'let/const/var, hoisting, closures, this, arrow functions, prototypes, equality, copying.',
    'PFS',
    [
        ('Scope and closures', [
            'let and const are block scoped; var is function scoped. const stops reassignment, not mutation.',
            'A closure is a function plus the variables around it where it was created. It keeps them alive, and sees their current values.',
        ]),
        ('this', [
            'Set by how a function is called: obj.f() → obj, new F() → the new object, f() → undefined in strict mode.',
            'Arrow functions have no this of their own; they use the one around them.',
        ]),
        ('Objects', [
            'A property not found on an object is looked up along its prototype chain. class is mostly nicer syntax over that.',
            'Objects are compared and passed around by reference. Spread copies one level only.',
        ]),
    ],
    [
        ('== vs ===', '=== compares without converting types. Use it by default.'),
        ('null vs undefined', 'Set to "nothing" on purpose · never given a value.'),
        ('Falsy', 'false, 0, -0, 0n, "", null, undefined, NaN. Everything else is truthy.'),
        ('?? vs ||', '?? falls back only on null or undefined; || on any falsy value, including 0 and "".'),
        ('typeof null', '"object", an old bug that was kept.'),
        ('call / apply / bind', 'Call with a given this: args one by one · as an array · return a new function.'),
        ('Copying', '{...o} is shallow. structuredClone(o) is deep, but not for functions.'),
        ('[10, 9, 1].sort()', '[1, 10, 9]: the default sort compares as text. Pass (a, b) => a - b.'),
    ],
    [
        card('var vs let vs const?',
             'var is function scoped and can be redeclared. let and const are block scoped. const can\'t be reassigned, but an object it holds can still be changed. Use const by default, let when you must reassign, and avoid var.'),
        card('What is hoisting, and what is the temporal dead zone?',
             'Declarations are processed before the code runs. Function declarations can be called before their line. var variables exist but are undefined until assigned. let, const and class exist too, but using them before their line throws a ReferenceError; that stretch is the temporal dead zone.'),
        card('What is a closure? Give a real use.',
             'A function that remembers the variables from where it was created, even after that outer function has returned. Uses: private state, event handlers, debounce, memoize.',
             code='''
             function counter() {
               let n = 0;                 // only the returned function can touch it
               return () => ++n;
             }
             const next = counter();
             next(); // 1
             next(); // 2
             ''', lang='ts'),
        card('What does this print, and how do you fix it?',
             'With var it prints 3, 3, 3: there\'s one shared i, and the callbacks run after the loop ends. With let it prints 0, 1, 2, because each iteration gets its own i.',
             code='''
             for (var i = 0; i < 3; i++) {
               setTimeout(() => console.log(i), 0);
             }
             ''', lang='ts'),
        card('How is this decided?',
             'By how the function is called: as a method (obj.f()) it\'s obj; with new it\'s the new object; with call, apply or bind it\'s what you pass; a plain call gives undefined in strict mode. Passing obj.f as a callback loses obj. Fix it with an arrow function or bind.'),
        card('Arrow function vs regular function?',
             'Arrow functions have no this, arguments or prototype of their own and can\'t be used with new. That makes them good for callbacks, and wrong for object methods that need this.'),
        card('How does prototypal inheritance work?',
             'Every object links to a prototype. If a property isn\'t on the object, JavaScript looks on its prototype, then that one\'s prototype, until it finds it or reaches null. Methods of a class live once on its prototype and are shared by all instances.', co='PF'),
        card('Write a debounce function.',
             'It waits until calls stop for a while, then runs once. Good for search boxes. Throttle is different: it runs at most once per interval, good for scroll.',
             code='''
             function debounce(fn, ms) {
               let t;
               return function (...args) {
                 clearTimeout(t);
                 t = setTimeout(() => fn.apply(this, args), ms);
               };
             }
             ''', lang='ts'),
    ],
)

ASYNC = topic(
    'js-async', 'Event loop and promises', 'JavaScript',
    'Call stack, tasks and microtasks, promises, async/await, Promise.all and friends, common mistakes.',
    'PFS',
    [
        ('Event loop', [
            'JavaScript runs your code on one thread: one thing at a time, each to the end.',
            'When the stack is empty: run all microtasks (promise callbacks), then one task (timer, click, network event), and repeat.',
            'A long calculation blocks everything, including clicks and painting.',
        ]),
        ('Promises', [
            'Pending, then fulfilled or rejected, once. then returns a new promise, so calls chain.',
            'async functions always return a promise. await pauses that function, not the thread.',
        ]),
    ],
    [
        ('Microtasks', 'Promise callbacks, queueMicrotask. All run before the next task.'),
        ('Tasks', 'setTimeout, events, messages.'),
        ('Promise.all', 'All results, or the first rejection.'),
        ('Promise.allSettled', 'Waits for all; each has a status. Never rejects.'),
        ('Promise.race', 'The first to settle, either way.'),
        ('Promise.any', 'The first to succeed.'),
        ('setTimeout(f, 0)', 'As soon as possible, after the current code and microtasks.'),
        ('AbortController', 'Cancels a fetch.'),
    ],
    [
        card('How does the event loop work?',
             'Your code runs on one call stack. Slow work such as timers and network is handled outside it, and its callbacks are queued. When the stack is empty, the loop runs every waiting microtask, then one task, then may repaint, and repeats. So callbacks never interrupt running code.'),
        card('In what order does this print?',
             'A, D, C, B. The plain code runs first (A, D). Then microtasks, so the promise callback (C). Then the timer task (B), even with a delay of 0.',
             code='''
             console.log('A');
             setTimeout(() => console.log('B'), 0);
             Promise.resolve().then(() => console.log('C'));
             console.log('D');
             ''', lang='ts'),
        card('Run requests one after another vs at the same time?',
             'await in a loop waits for each one before starting the next. If they don\'t depend on each other, start them together and await Promise.all.',
             code='''
             // One by one: total = sum of the times
             for (const id of ids) users.push(await getUser(id));

             // Together: total = the slowest one
             const users2 = await Promise.all(ids.map(getUser));
             ''', lang='ts'),
        card('Promise.all vs allSettled vs race vs any?',
             'all: every result, but rejects as soon as one fails. allSettled: waits for all and reports each. race: settles with the first to finish, good or bad. any: the first success, rejecting only if all fail.'),
        card('How do errors work with async/await?',
             'A rejected promise makes await throw, so use try/catch. Without await or .catch, the error escapes as an unhandled rejection. Note that fetch only rejects on network failure; a 404 or 500 still resolves, so check response.ok.'),
        card('Why doesn\'t await work inside forEach?',
             'forEach ignores the promises its callback returns, so the code after it runs before the work is done. Use for…of to go in order, or Promise.all with map to go in parallel.'),
        card('JavaScript is single threaded. How does it handle many requests?',
             'It doesn\'t wait. The browser or Node.js handles I/O in the background and queues a callback when it\'s ready, so one thread can juggle many requests. Heavy CPU work is the weak spot: move it to a Web Worker or worker thread.', co='PF'),
    ],
)

TS = topic(
    'typescript', 'TypeScript', 'JavaScript',
    'Structural typing, unions and narrowing, type vs interface, generics, unknown vs any, utility types.',
    'PF',
    [
        ('The idea', [
            'Types are checked while you write and build, then removed. Nothing is checked at run time.',
            'Structural typing: if the shape fits, the type fits, whatever its name.',
        ]),
        ('Daily tools', [
            'Unions plus narrowing (typeof, in, ===) let the compiler follow your checks.',
            'Generics keep the link between input and output types.',
            'Turn on strict. Validate data from outside (an API, a form) at run time, for example with Zod.',
        ]),
    ],
    [
        ('any', 'Turns checking off.'),
        ('unknown', 'Any value, but you must check it before use.'),
        ('never', 'Can\'t happen: a function that never returns, an impossible case.'),
        ('Partial<T> / Required<T>', 'All properties optional / required.'),
        ('Pick<T, K> / Omit<T, K>', 'Keep some properties / drop some.'),
        ('Record<K, V>', 'An object with keys K and values V.'),
        ('keyof / typeof', 'The property names of a type / the type of a value.'),
        ('as const', 'Keep exact literal values, read-only.'),
    ],
    [
        card('type vs interface?',
             'Both describe object shapes. interface can be extended and declared again to add to it, which suits public APIs. type can also name unions, tuples and mapped types. Pick one style for objects; use type when you need a union.'),
        card('any vs unknown vs never?',
             'any switches off checking and spreads. unknown also accepts anything, but makes you check before using it, so it\'s the safe choice for outside data. never is the type with no values: use it to prove that every case is handled.'),
        card('What is a discriminated union?',
             'A union whose members share one literal field. Checking that field tells TypeScript which member you have. It\'s ideal for loading, error and success states, because impossible combinations can\'t be written.',
             code='''
             type State =
               | { status: 'loading' }
               | { status: 'error'; message: string }
               | { status: 'ok'; data: User[] };

             function view(s: State) {
               switch (s.status) {
                 case 'loading': return 'Loading…';
                 case 'error': return s.message;       // message exists here
                 case 'ok': return s.data.length;
               }
             }
             ''', lang='ts'),
        card('When do you use generics?',
             'When a function or type works with many types but must remember which one. Constrain with extends when you need certain properties.',
             code='''
             function byKey<T, K extends keyof T>(items: T[], key: K): T[K][] {
               return items.map((x) => x[key]);
             }
             byKey([{ id: 1, name: 'A' }], 'name'); // string[]
             ''', lang='ts'),
        card('What does structural typing mean? How is it different from Java?',
             'Two types are compatible if their members match, even with no declared link. In Java a class must say implements. So in TypeScript a plain object with the right fields can be passed wherever the interface is expected.'),
        card('Does TypeScript protect you from bad API data?',
             'No. Types are erased at build time, so `as User` is only a promise you make. Validate at the edge with a schema library such as Zod and derive the type from the schema, so the two can\'t drift apart.'),
    ],
)

TOPICS = [CORE, ASYNC, TS]
