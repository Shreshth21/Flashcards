"""React, Next.js, and the light "defend your resume" topics: Postgres and MongoDB."""
from techlib import card, topic

REACT_CORE = topic(
    'react-core', 'Rendering and hooks', 'React',
    'Reconciliation and keys, hook rules, useState, useEffect deps and cleanup, stale closures, useRef, forms, custom hooks.',
    'SP',
    [
        ('Rendering', [
            'A render is React calling your component to get JSX; it then diffs the new tree against the old (reconciliation) and commits only the DOM changes.',
            'Same element type at the same position → update in place; different type → unmount and remount. In lists, keys say which item is which.',
            'A component re-renders when its state changes, its parent re-renders, or a context it reads changes.',
        ]),
        ('Hooks', [
            'Call hooks at the top level of components or custom hooks, never in conditions or loops: React tracks them by call order.',
            'useState updates are queued and batched; use the function form (setN(n => n + 1)) when the next value depends on the previous.',
            'useEffect runs after paint; list every reactive value in its deps; return a cleanup for subscriptions, timers and requests.',
            'useRef holds a mutable value that survives renders without causing one (DOM nodes, timer ids, previous values).',
        ]),
        ('State design', [
            'Controlled inputs: React state is the source of truth. Uncontrolled: the DOM holds it, read via a ref or FormData.',
            'Lift shared state to the closest common parent; pass it down with callbacks.',
            'Custom hooks (useSomething) share stateful logic, not state.',
        ]),
    ],
    [
        ('Reconciliation', 'Diff by type and position; keys identify list items.'),
        ('Keys', 'Stable unique ids; index keys break on reorder, insert, delete.'),
        ('Rules of hooks', 'Top level only, only from components or hooks.'),
        ('Functional update', 'setCount(c => c + 1) avoids stale values.'),
        ('useEffect deps', '[] once on mount · [a, b] when they change · none: every render.'),
        ('Cleanup', 'Runs before the next effect and on unmount.'),
        ('Stale closure', 'A callback sees the values from the render it was created in.'),
        ('useRef', 'Mutable .current, no re-render on change.'),
        ('useLayoutEffect', 'Runs before paint: measure DOM, avoid flicker.'),
    ],
    [
        card('What is the virtual DOM and how does reconciliation work?',
             'Rendering produces a tree of React elements (plain objects). On an update React renders a new tree, compares it with the previous one, and applies only the differences to the real DOM. Heuristics keep it O(n): elements of a different type replace the whole subtree; the same type updates props in place; children in lists are matched by key.'),
        card('Why do lists need keys, and why not use the index?',
             'Keys tell React which item is which between renders, so it can move, insert and delete items instead of re-creating them. With index keys, inserting or reordering shifts every key, so React reuses the wrong component instance: input values, focus and local state end up on the wrong row. Use a stable id from the data.'),
        card('What are the rules of hooks, and why do they exist?',
             'Only call hooks at the top level (not in conditions, loops or after an early return) and only from function components or custom hooks. React stores hook state in a list per component and matches each call by its order; a conditional hook shifts the order and mixes up state.'),
        card('Why doesn\'t state update immediately, and when do you use a functional update?',
             'setState schedules a re-render; the variable in this render keeps its old value, and updates are batched. When the new value depends on the old one, pass a function so each update gets the latest value.',
             code='''
             // Adds 1, not 3: all three read the same `count`
             setCount(count + 1); setCount(count + 1); setCount(count + 1);

             // Adds 3
             setCount(c => c + 1); setCount(c => c + 1); setCount(c => c + 1);
             ''', lang='ts'),
        card('How do useEffect dependencies and cleanup work?',
             'The effect runs after render when any dependency changed (empty array: only after mount; no array: after every render). Include every prop, state or function from the component that it uses. The cleanup function runs before the effect runs again and on unmount: unsubscribe, clear timers, abort requests.',
             code='''
             useEffect(() => {
               const ctrl = new AbortController();
               fetch(`/api/users/${id}`, { signal: ctrl.signal })
                 .then(r => r.json()).then(setUser).catch(() => {});
               return () => ctrl.abort();      // stale request can't overwrite newer data
             }, [id]);
             ''', lang='ts',
             fu=('Why does my effect run twice in development?', 'StrictMode mounts, unmounts and remounts components in dev to catch missing cleanups. It doesn\'t happen in production.')),
        card('What is a stale closure in React?',
             'A function created during a render captures that render\'s props and state. If it lives on (an interval, a listener, an effect with missing deps) it keeps seeing the old values. Fix by listing the values as dependencies, using a functional state update, or reading the latest value from a ref.',
             code='''
             useEffect(() => {
               const t = setInterval(() => setCount(c => c + 1), 1000); // not count + 1
               return () => clearInterval(t);
             }, []);
             ''', lang='ts'),
        card('What is useRef for?',
             'A box (.current) that persists across renders and doesn\'t trigger a re-render when changed. Uses: a DOM node (focus, measure, scroll), timer or request ids, the previous value of a prop, or any mutable value the UI doesn\'t display.'),
        card('Controlled vs uncontrolled components?',
             'Controlled: the input\'s value comes from React state and onChange updates it; easy validation, formatting and conditional UI. Uncontrolled: the DOM keeps the value (defaultValue) and you read it via a ref or FormData on submit; less code and fewer re-renders for simple forms. Libraries like React Hook Form lean uncontrolled for performance.'),
        card('What does "lifting state up" mean, and what about prop drilling?',
             'When two siblings need the same data, move the state to their closest common parent and pass it down as props with callbacks to change it; one source of truth. If that means threading props through many layers that don\'t use them (prop drilling), use composition (pass children), Context, or a state library.'),
        card('What is a custom hook?',
             'A function whose name starts with use and that calls other hooks, to reuse stateful logic between components. Each component calling it gets its own independent state; it shares logic, not state.',
             code='''
             function useDebounced<T>(value: T, ms = 300) {
               const [v, setV] = useState(value);
               useEffect(() => {
                 const t = setTimeout(() => setV(value), ms);
                 return () => clearTimeout(t);
               }, [value, ms]);
               return v;
             }
             ''', lang='ts'),
        card('useEffect vs useLayoutEffect?',
             'useEffect runs after the browser paints, so it doesn\'t block the screen: data fetching, subscriptions, logging. useLayoutEffect runs synchronously after DOM changes but before paint: use it only to measure layout and adjust (tooltip position) without a visible flicker.', co='P'),
    ],
)

REACT_ADV = topic(
    'react-advanced', 'Performance and modern React', 'React',
    'Re-renders, memo, useMemo vs useCallback, Context vs Redux, batching and transitions, Suspense, Server Components, React 19.',
    'P',
    [
        ('Re-renders and memoization', [
            'Re-renders are usually cheap; measure with the React DevTools Profiler before optimising.',
            'React.memo skips a child\'s render when its props are shallow-equal; useMemo caches a value; useCallback caches a function so a memoized child sees the same prop.',
            'Context re-renders every consumer when its value changes; split contexts or memoize the value.',
        ]),
        ('React 18 and 19', [
            '18: createRoot, automatic batching everywhere, transitions (useTransition, useDeferredValue), Suspense for data and streaming SSR.',
            '19: Actions (async transitions, useActionState, useOptimistic, form action), the use() API, ref as a regular prop, Server Components and Server Functions stable.',
            'The React Compiler can add memoization automatically (separate tool, not part of React 19).',
        ]),
        ('App structure', [
            'Server state (from APIs) belongs in a data library like TanStack Query; client state in useState, Context or a store (Redux Toolkit, Zustand).',
            'Split code with React.lazy + Suspense; catch render errors with an error boundary.',
        ]),
    ],
    [
        ('React.memo', 'Skip render if props are shallow-equal.'),
        ('useMemo', 'Cache an expensive value between renders.'),
        ('useCallback', 'Cache a function identity (for memo children, effect deps).'),
        ('Context', 'Avoids prop drilling; every consumer re-renders on change.'),
        ('Redux', 'One store, actions, reducers, selectors; DevTools; for big shared state.'),
        ('Batching', 'React 18: all updates in one tick → one render.'),
        ('useTransition', 'Mark an update non-urgent; input stays responsive.'),
        ('Suspense', 'Show a fallback while a lazy component or data loads.'),
        ('Server Components', 'Run only on the server, no JS shipped, can\'t use state or effects.'),
        ('Error boundary', 'Class with getDerivedStateFromError; catches render errors below it.'),
    ],
    [
        card('When does a React component re-render?',
             'When its own state changes, when its parent re-renders (even with the same props, unless it is memoized), or when a context it reads changes. A prop change alone never causes a render; it is always the parent rendering. Re-rendering is usually fine; only optimise what the Profiler shows is slow.'),
        card('What does React.memo do and when does it fail?',
             'It wraps a component so React skips rendering it when its props are shallow-equal to last time. It fails when a parent passes a new object, array or inline function every render, because those are new references each time: stabilise them with useMemo and useCallback, or pass primitives.',
             code='''
             const Row = memo(function Row({ item, onSelect }: Props) { ... });

             // In the parent: keep onSelect the same function between renders
             const onSelect = useCallback((id: string) => setSelected(id), []);
             ''', lang='ts'),
        card('useMemo vs useCallback?',
             'useMemo(() => compute(a, b), [a, b]) caches a computed value until a dependency changes: expensive calculations, or keeping an object identity stable. useCallback(fn, deps) caches the function itself; it is useMemo(() => fn, deps). Both only help when something compares identities (memo children, effect deps) or the computation is genuinely costly.'),
        card('Context vs Redux (or another store)?',
             'Context passes a value down the tree without prop drilling; good for rarely changing data like theme, locale or the signed-in user. Every consumer re-renders whenever the value changes, and there is no tooling. Redux Toolkit (or Zustand) is for large, frequently changing shared client state: selectors so components subscribe to slices, middleware, DevTools time travel. Server data is better in TanStack Query or RTK Query.', co='SP'),
        card('What is automatic batching in React 18?',
             'React groups several state updates into one re-render. Before 18 that only happened inside React event handlers; with createRoot it also happens in promises, timeouts and native handlers. flushSync opts out when you need the DOM updated immediately.', co='SP'),
        card('What do useTransition and useDeferredValue do?',
             'They mark work as non-urgent so urgent updates (typing, clicking) stay responsive. useTransition wraps a state update in startTransition and gives an isPending flag; React can interrupt that render if new input arrives. useDeferredValue gives a lagging copy of a value to render the heavy part (a big filtered list) from.',
             code='''
             const [isPending, startTransition] = useTransition();
             function onChange(e: ChangeEvent<HTMLInputElement>) {
               setQuery(e.target.value);                       // urgent
               startTransition(() => setFilter(e.target.value)); // can wait
             }
             ''', lang='ts'),
        card('How do code splitting and Suspense work?',
             'React.lazy(() => import(\'./Settings\')) loads a component\'s code only when it first renders. Wrap it in <Suspense fallback={…}>, which shows the fallback until the code (or, with a Suspense-enabled data library or use(), the data) is ready. Typically used per route.', co='SP'),
        card('What are React Server Components, at a glance?',
             'Components that run only on the server (at build time or per request): they can be async, read databases or files directly, and send rendered output, not their code, to the browser, so bundles shrink. They can\'t use state, effects or browser APIs; interactive parts are Client Components marked \'use client\', which Server Components can render and pass serializable props to. Next.js App Router uses them by default.'),
        card('What is new in React 19?',
             'Actions: async functions in transitions handle pending state, errors and optimistic updates; forms accept action={fn}; with useActionState and useOptimistic (and useFormStatus in react-dom). The use() API reads a promise or context, even conditionally. ref is a regular prop (forwardRef no longer needed), <Context> works as a provider, and document metadata (title, meta) can be rendered anywhere. Server Components and Server Functions are stable.'),
        card('What does StrictMode do?',
             'In development only, it renders components twice and runs effects mount → cleanup → mount again, to surface impure renders and effects without proper cleanup. It also warns about deprecated APIs. Nothing changes in production.', co='SP'),
        card('What is an error boundary?',
             'A component that catches errors thrown while rendering its children and shows a fallback instead of unmounting the whole app. It must be a class with static getDerivedStateFromError (and componentDidCatch for logging), or use a library like react-error-boundary. It does not catch errors in event handlers or async code.', co='SP'),
    ],
)

NEXT = topic(
    'nextjs', 'Next.js essentials', 'Next.js',
    'App Router vs Pages, server vs client components, SSR, SSG, ISR, CSR, hydration, server actions, caching.',
    'P',
    [
        ('Routing', [
            'App Router (app/, Next 13.4+): nested layouts, Server Components by default, loading and error files, streaming.',
            'Pages Router (pages/): every page is a Client Component, data via getServerSideProps / getStaticProps.',
        ]),
        ('Rendering', [
            'SSR per request, SSG at build, ISR = SSG regenerated in the background, CSR in the browser.',
            'Hydration attaches React to server-rendered HTML; server and first client render must match.',
            'Server Actions (\'use server\') are functions the client calls like RPC: forms and mutations without API routes.',
        ]),
    ],
    [
        ('App vs Pages', 'Layouts + RSC + streaming · getServerSideProps / getStaticProps.'),
        ('\'use client\'', 'Marks the boundary where client JS starts.'),
        ('SSR / SSG / ISR / CSR', 'Per request · at build · rebuilt after revalidate seconds · in the browser.'),
        ('Hydration mismatch', 'Date.now(), Math.random(), window checks in render.'),
        ('Server Actions', '\'use server\' async functions; validate and authorize inside.'),
        ('Caching', 'fetch cache / revalidate, revalidatePath, revalidateTag; Next 15 fetches are uncached by default.'),
    ],
    [
        card('App Router vs Pages Router?',
             'The Pages Router (pages/) maps files to routes; pages are client components that get data from getServerSideProps or getStaticProps. The App Router (app/, stable since Next 13.4) adds nested layouts that persist between pages, React Server Components by default, async components that fetch directly, loading.tsx / error.tsx per segment, streaming, and Server Actions. New projects use the App Router.'),
        card('Server vs client components in Next.js?',
             'In the App Router every component is a Server Component unless its file starts with \'use client\'. Server Components fetch data and use secrets on the server and ship no JS. Client Components are needed for state, effects, event handlers and browser APIs. Keep \'use client\' at the leaves (a button, a form) and pass server-fetched data down as props.'),
        card('SSR vs SSG vs ISR vs CSR?',
             'SSR renders HTML on every request: always fresh, slower and costs server time (dashboards, per-user pages). SSG renders at build time: fastest, served from a CDN, but stale until the next build (docs, marketing). ISR is SSG that regenerates a page in the background after a revalidate interval or on demand (product pages). CSR sends a shell and renders in the browser: fine behind a login, poor for SEO.'),
        card('What is hydration, and what causes a hydration mismatch?',
             'The server sends HTML; in the browser React renders the same tree and attaches event handlers to the existing DOM instead of rebuilding it. If the first client render differs from the server HTML (Date.now(), Math.random(), locale formatting, typeof window checks, invalid HTML nesting), React warns and may re-render that part on the client. Move browser-only values into an effect.'),
        card('What are Server Actions?',
             'Async functions marked \'use server\' that run on the server but can be called from client code or passed as a form\'s action; Next creates the endpoint. Used for mutations (create a post, update a profile) without writing API routes, and they work with progressive enhancement. Treat them as public endpoints: validate input and check authorization inside.',
             code='''
             // app/actions.ts
             'use server';
             export async function addTodo(formData: FormData) {
               const title = String(formData.get('title') ?? '').trim();
               if (!title) return;
               await db.todo.create({ data: { title } });
               revalidatePath('/todos');
             }
             // <form action={addTodo}><input name="title" /></form>
             ''', lang='ts'),
        card('How does caching work in the Next.js App Router?',
             'Several layers: fetch results can be cached on the server with a revalidate time or tags, whole routes can be statically rendered and cached, and the client router caches visited segments. Invalidate with revalidatePath or revalidateTag after a mutation. Defaults changed in Next 15: fetch and GET route handlers are no longer cached unless you opt in (cache: \'force-cache\', or the newer \'use cache\' directive).'),
    ],
)

POSTGRES = topic(
    'postgres', 'Postgres essentials', 'Postgres',
    'MVCC and VACUUM, JSONB vs JSON, B-tree vs GIN indexes, EXPLAIN ANALYZE.',
    'P',
    [
        ('Concurrency', [
            'MVCC: an UPDATE writes a new row version; readers see the version valid for their snapshot, so reads never block writes.',
            'Dead versions are cleaned by VACUUM (autovacuum); long transactions stop it and the table bloats.',
        ]),
        ('Types and indexes', [
            'JSONB: binary, indexable, keys deduplicated. JSON: the exact text.',
            'B-tree for equality and ranges; GIN for JSONB, arrays and full-text; also GiST, BRIN, hash, partial and expression indexes.',
            'EXPLAIN ANALYZE runs the query and shows actual times and rows per node.',
        ]),
    ],
    [
        ('MVCC', 'New row version per update; snapshots for readers.'),
        ('VACUUM', 'Reclaims dead tuples; ANALYZE updates statistics.'),
        ('JSONB', 'Use it; GIN index for @> and ? queries.'),
        ('Partial index', 'CREATE INDEX … WHERE status = \'PENDING\'.'),
        ('EXPLAIN (ANALYZE, BUFFERS)', 'Actual time, rows, and pages read per node.'),
    ],
    [
        card('What is MVCC in Postgres, and why does it need VACUUM?',
             'Multi-version concurrency control: an UPDATE doesn\'t overwrite the row but writes a new version, and DELETE marks the old one dead. Each transaction reads the versions visible in its snapshot, so readers never block writers. Dead versions stay on disk until VACUUM (run automatically by autovacuum) marks the space reusable. Long-running transactions keep old versions alive and cause bloat.'),
        card('JSONB vs JSON in Postgres?',
             'JSON stores the exact input text (whitespace, key order, duplicate keys) and re-parses it on every access. JSONB stores a parsed binary form: slightly slower to write, much faster to query, supports containment operators (@>, ?) and GIN indexes. Use JSONB unless you must keep the original text.',
             code='''
             CREATE INDEX idx_events_payload ON events USING GIN (payload);
             SELECT * FROM events WHERE payload @> '{"type": "refund"}';
             ''', lang='sql'),
        card('B-tree vs GIN (and other Postgres index types)?',
             'B-tree (default): equality, ranges, sorting and prefix LIKE on scalar columns. GIN: an inverted index for values that contain many keys (JSONB, arrays, full-text tsvector). Also GiST (geometry, ranges, nearest-neighbour), BRIN (tiny indexes for huge, naturally ordered tables like logs by time), and partial or expression indexes.'),
        card('How do you use EXPLAIN ANALYZE in Postgres?',
             'EXPLAIN shows the planned tree with estimated cost and rows; EXPLAIN ANALYZE actually runs it and adds real time and rows per node (BUFFERS adds pages read). Look for Seq Scans on big tables, estimates far off from actual rows (run ANALYZE), nested loops over many rows, and sorts spilling to disk. Wrap writes in BEGIN … ROLLBACK, since it really executes.'),
    ],
)

MONGO = topic(
    'mongodb', 'MongoDB essentials', 'MongoDB',
    'Embed vs reference, indexes, the aggregation pipeline, SQL vs NoSQL.',
    'PS',
    [
        ('Modelling', [
            'Design for the queries: data read together is stored together.',
            'Embed one-to-few and owned data; reference one-to-many-unbounded and shared data. Documents max 16 MB.',
        ]),
        ('Querying', [
            'Single-field, compound (ESR: equality, sort, range), multikey (arrays), text and TTL indexes; check with explain().',
            'Aggregation pipeline: $match → $group → $sort → $project, $lookup for joins.',
            'Multi-document ACID transactions exist (4.0+ replica sets, 4.2 sharded) but good modelling rarely needs them.',
        ]),
    ],
    [
        ('Embed', 'One-to-few, read together, owned by the parent.'),
        ('Reference', 'Unbounded or shared; $lookup or a second query.'),
        ('ESR rule', 'Compound index fields: Equality, Sort, Range.'),
        ('Pipeline', '$match early, then $group, $sort, $project, $lookup.'),
        ('SQL vs NoSQL', 'Relations and transactions · flexible schema and horizontal scale.'),
    ],
    [
        card('Embed or reference in MongoDB?',
             'Embed when the data is read with its parent, belongs to it, and stays small: an order\'s line items, a user\'s addresses. Reference (store ids) when the related set grows without bound, is shared by many documents, or is updated on its own: a product\'s reviews, authors shared across books. Documents are capped at 16 MB.'),
        card('How do indexes work in MongoDB?',
             'B-tree indexes like SQL: single-field, compound, multikey (one entry per array element), text, geospatial, and TTL (expire documents). For compound indexes follow ESR: equality fields first, then sort fields, then range fields. Without a matching index a query does a full collection scan (COLLSCAN in explain()).',
             code='''
             db.orders.createIndex({ customerId: 1, createdAt: -1 });
             db.orders.find({ customerId: 7 }).sort({ createdAt: -1 }).explain("executionStats");
             ''', lang='ts'),
        card('What is the aggregation pipeline?',
             'A sequence of stages that transform documents, like a SQL query built step by step: $match (WHERE), $group (GROUP BY), $sort, $project (SELECT), $lookup (LEFT JOIN), $unwind (flatten arrays). Put $match first so indexes are used and fewer documents flow through.',
             code='''
             db.orders.aggregate([
               { $match: { status: "PAID" } },
               { $group: { _id: "$customerId", total: { $sum: "$amount" } } },
               { $sort: { total: -1 } },
               { $limit: 5 }
             ]);
             ''', lang='ts'),
        card('SQL vs NoSQL: when would you pick MongoDB?',
             'Pick a relational database for related data with integrity rules, complex joins and multi-row transactions (payments, orders, inventory). Pick a document store when records are self-contained with varying shapes, you read whole aggregates by key, and you need easy horizontal scaling (catalogs, content, events, user profiles). Many systems use both.'),
    ],
)

TOPICS = [REACT_CORE, REACT_ADV, NEXT, POSTGRES, MONGO]
