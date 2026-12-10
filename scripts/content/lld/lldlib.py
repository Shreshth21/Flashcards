"""
Helpers shared by the LLD content scripts: writing chapter JSON, class-diagram layout, and the
"used in" registry (each problem lists the patterns it uses; each pattern page lists the problems).
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
OUT = os.path.join(ROOT, 'content/lld/chapters')
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(ROOT, 'content/lld/catalog.json')) as f:
    CATALOG = {c['slug']: c for c in json.load(f)['chapters']}

# pattern slug -> [(problem number, {'chapter', 'note'})]
USES = {}


def write(slug, data):
    with open(os.path.join(OUT, f'{slug}.json'), 'w') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write('\n')


def uses(problem, notes):
    """Record which patterns a problem uses: {pattern slug: one-line note}."""
    for p, note in notes.items():
        assert CATALOG[p]['kind'] == 'block', p
        USES.setdefault(p, []).append((CATALOG[problem]['number'], {'chapter': problem, 'note': note}))


def used_in(pattern):
    return [u for _, u in sorted(USES.get(pattern, []), key=lambda x: x[0])]


# ---------------------------------------------------------------- class diagrams
# Must match ClassView in src/visual/Player.tsx.
HEAD, STEREO, LINE = 22, 12, 14
MONO_CH, NAME_CH, STEREO_CH, PAD = 6.1, 7.0, 5.6, 18


def C(id, name, stereo=None, f=None, m=None):
    c = {'id': id, 'name': name}
    if stereo:
        c['stereo'] = stereo
    if f:
        c['fields'] = f
    if m:
        c['methods'] = m
    return c


def R(frm, to, kind, label=None):
    r = {'from': frm, 'to': to, 'kind': kind}
    if label:
        r['label'] = label
    return r


def height(c):
    lines = len(c.get('fields', [])) + len(c.get('methods', []))
    return HEAD + (STEREO if c.get('stereo') else 0) + (lines * LINE + 10 if lines else 0) + (4 if c.get('fields') and c.get('methods') else 0)


def need(c):
    stereo = len(c['stereo']) + 2 if c.get('stereo') else 0
    text = max([len(t) for t in c.get('fields', []) + c.get('methods', [])] or [0])
    return max(len(c['name']) * NAME_CH, stereo * STEREO_CH, text * MONO_CH) + PAD


def classes(label, rows, relations, width=340, gap=44, margin=6, col_gap=12):
    """Lay out rows of classes: each row splits the width into equal slots, boxes centred in them."""
    out, y = [], 8
    for row in rows:
        slot = (width - 2 * margin - col_gap * (len(row) - 1)) / len(row)
        for i, c in enumerate(row):
            n = need(c)
            if n > slot + 0.5:
                print(f'  warning: {c["name"]} needs {n:.0f}px, slot is {slot:.0f}px ({label})')
            w = round(min(slot, max(n, 84)))
            x = round(margin + i * (slot + col_gap) + (slot - w) / 2)
            out.append({**c, 'x': x, 'y': y, 'w': w})
        y += max(height(c) for c in row) + gap
    ids = {c['id'] for c in out}
    for r in relations:
        assert r['from'] in ids and r['to'] in ids, (label, r)
    return {'kind': 'classes', 'width': width, 'height': y - gap + 8, 'classes': out, 'relations': relations}


def diagram(id, title, caption, panel, input=None):
    title = 'Class diagram' if title == 'Classes' else title
    input = input or f"{len(panel['classes'])} classes"
    return {'id': id, 'title': title, 'visual': {'input': input, 'steps': [{'caption': caption, 'panels': [panel]}]}}


# ---------------------------------------------------------------- problems
def problem(slug, blurb, ask, problem_text, core, decisions, followups, cards, diagrams, used, minutes=5):
    """A problem write-up without code. `ask` is [(question, why)]; `used` is {pattern: note}."""
    entry = CATALOG[slug]
    assert entry['kind'] == 'design', slug
    uses(slug, used)
    write(slug, {
        'slug': slug,
        'title': entry['title'],
        'kind': 'design',
        'blurb': blurb,
        'readMinutes': minutes,
        'askFirst': [{'q': q, 'why': w} for q, w in ask],
        'recap': [
            {'heading': 'The problem', 'body': [problem_text]},
            {'heading': 'Core classes', 'bullets': core},
            {'heading': 'Key decisions', 'bullets': decisions},
            {'heading': 'Likely follow-ups', 'bullets': followups},
        ],
        'cards': [card(i, k) for i, k in enumerate(cards, start=1)],
        'diagrams': diagrams,
        **({'code': code_of(slug)} if code_of(slug) else {}),
    })


def card(i, k):
    """k = (q, a) or (q, a, extras) with extras: bullets, diagram, followUp=(q, a)."""
    q, a, *rest = k
    d = {'id': f'c{i:02d}', 'q': q, 'a': a}
    extra = rest[0] if rest else {}
    if 'bullets' in extra:
        d['bullets'] = extra['bullets']
    if 'diagram' in extra:
        d['diagram'] = extra['diagram']
    if 'followUp' in extra:
        d['followUp'] = {'q': extra['followUp'][0], 'a': extra['followUp'][1]}
    return d


# ---------------------------------------------------------------- patterns and principles
def pattern(slug, title, blurb, recap, cards, code=None, used_note=None):
    """A pattern or principle page. `used_note` is Parking lot's note (the problem with code);
    every other problem registers its own through problem(..., used=...)."""
    entry = CATALOG[slug]
    assert entry['kind'] == 'block' and title == entry['title'], (slug, title)
    if used_note:
        uses('parking-lot', {slug: used_note})
    d = {'slug': slug, 'title': title, 'kind': 'block', 'blurb': blurb, 'readMinutes': 3, 'recap': recap, 'cards': cards, 'diagrams': []}
    u = used_in(slug)
    if u:
        d['usedIn'] = u
    if code is None:
        from sketches import SKETCHES
        code = SKETCHES.get(slug)
    if code:
        d['code'] = {'language': 'Java', 'files': [{'path': code[0], 'code': code[1].strip('\n'), 'key': True, 'about': 'A minimal sketch'}]}
    write(slug, d)


def sections(*pairs):
    """(heading, text-or-list) pairs: a string becomes one paragraph, a list becomes bullets."""
    return [{'heading': h, 'body': [x]} if isinstance(x, str) else {'heading': h, 'bullets': x} for h, x in pairs]


def cards_of(*pairs):
    return [card(i, k) for i, k in enumerate(pairs, start=1)]


# ---------------------------------------------------------------- code
CODE_ROOT = os.path.join(ROOT, 'content/lld/code')
# slug → (Java package, three key files with what each is for). Paths are relative to the package.
CODE = {
    'tic-tac-toe': ('tictactoe', [('service/WinChecker.java', 'O(1) win check: counters per row, column and diagonal'),
                                  ('service/Game.java', 'Turns, status and undo; never prints'),
                                  ('player/Player.java', 'Human or bot, interchangeable (Strategy)')]),
    'snake-and-ladder': ('snakeladder', [('model/Board.java', 'One map of jumps, validated when built'),
                                         ('service/Game.java', 'Turn queue; finished players leave it'),
                                         ('dice/Dice.java', 'Passed in, so tests use FixedDice')]),
    'lru-cache': ('lrucache', [('LRUCache.java', 'Map + list, O(1) get and put, one lock'),
                               ('DoublyLinkedList.java', 'Usage order with dummy head and tail'),
                               ('Node.java', 'Keeps its key so eviction can clean the map')]),
    'vending-machine': ('vendingmachine', [('state/HasMoneyState.java', 'Checks price, stock and change before selling'),
                                           ('VendingMachine.java', 'Forwards each button to the current state'),
                                           ('model/CoinBox.java', 'Greedy change from the coins actually inside')]),
    'logging-framework': ('logframework', [('core/Logger.java', 'Filters by level, then walks up to parent loggers'),
                                           ('appender/AsyncAppender.java', 'Queue + writer thread; never drops errors'),
                                           ('core/LoggerFactory.java', 'One logger per name, parents from the dots')]),
    'rate-limiter': ('ratelimiter', [('limiter/Bucket.java', 'Lazy refill and take, synchronized per client'),
                                     ('limiter/TokenBucketLimiter.java', 'A bucket per client in a ConcurrentHashMap'),
                                     ('limiter/SlidingWindowLimiter.java', 'The exact alternative, one timestamp per request')]),
    'elevator-system': ('elevator', [('model/Elevator.java', 'LOOK: serve stops ahead, then turn round'),
                                     ('dispatch/NearestCarStrategy.java', 'Which car answers a hall call'),
                                     ('ElevatorSystem.java', 'Hall calls via the dispatcher, car calls direct')]),
    'splitwise': ('splitwise', [('service/BalanceSheet.java', 'Net balances and greedy debt simplification'),
                                ('split/EqualSplit.java', 'Leftover paise go to the first people'),
                                ('split/PercentSplit.java', 'Validates 100% and fixes rounding')]),
    'bookmyshow': ('bookmyshow', [('model/Show.java', 'All-or-nothing seat holds under the show\'s lock'),
                                  ('booking/BookingService.java', 'Hold, pay, confirm; release or refund'),
                                  ('model/ShowSeat.java', 'Status per show; an expired hold counts as free')]),
    'library-management': ('library', [('service/LibraryService.java', 'Checkout rules, returns, fines and holds'),
                                       ('model/BookCopy.java', 'One physical copy and its status'),
                                       ('policy/FinePolicy.java', 'Fine rules per membership type')]),
    'atm': ('atm', [('state/AuthenticatedState.java', 'Check notes, debit, dispense, reverse on a jam'),
                    ('cash/NoteHandler.java', 'Chain of note handlers: ₹2000 → ₹500 → …'),
                    ('state/HasCardState.java', 'PIN check; the third wrong PIN keeps the card')]),
    'hotel-booking': ('hotel', [('model/Room.java', 'Bookings by date; overlap check under the room\'s lock'),
                                ('service/BookingService.java', 'Search, idempotent book, cancel'),
                                ('model/Stay.java', 'The overlap rule: check-out day is free')]),
    'notification-service': ('notification', [('service/NotificationService.java', 'Dedupe, priority queues, retries, dead letters'),
                                               ('channel/ChannelFactory.java', 'Channel type → sender'),
                                               ('channel/Channel.java', 'One interface for every channel')]),
    'pub-sub-queue': ('pubsub', [('broker/Topic.java', 'Append-only log; readers wait on a condition'),
                                 ('broker/Subscription.java', 'Own offset and thread; advance after success'),
                                 ('broker/Broker.java', 'Publish and subscribe')]),
    'chess': ('chess', [('model/Board.java', 'Legal moves: apply, test the king, undo'),
                        ('piece/Pawn.java', 'All the pawn special cases in one place'),
                        ('game/Game.java', 'Turns, undo, check, checkmate and stalemate')]),
    'ride-sharing': ('ridesharing', [('service/RideService.java', 'Widen the search ring; assign with compare-and-set'),
                                     ('geo/LocationIndex.java', 'Drivers bucketed by grid cell'),
                                     ('model/Ride.java', 'Allowed state changes; observers')]),
    'food-delivery': ('fooddelivery', [('order/OrderService.java', 'Builds the bill and assigns a partner'),
                                       ('pricing/PriceDecorator.java', 'Each bill line wraps the one before'),
                                       ('order/OrderState.java', 'Which state can follow which')]),
    'task-scheduler': ('scheduler', [('core/Scheduler.java', 'Heap by next run, dispatcher thread, worker pool'),
                                     ('trigger/Trigger.java', 'When a task runs next'),
                                     ('trigger/FixedRate.java', 'Fixed rate vs fixed delay')]),
    'stock-exchange': ('exchange', [('model/OrderBook.java', 'Price-time priority, partial fills, lazy cancel'),
                                    ('engine/MatchingEngine.java', 'Sequencer and one thread per symbol'),
                                    ('model/Order.java', 'Remaining quantity and status')]),
}


def code_of(slug):
    """The problem's Java files (key files first), or None if it has no code yet."""
    if slug not in CODE:
        return None
    pkg, keys = CODE[slug]
    src = os.path.join(CODE_ROOT, slug, 'src')
    about = dict(keys)
    order = [k for k, _ in keys]
    files = []
    for dirpath, _, names in os.walk(os.path.join(src, pkg)):
        for n in names:
            if n.endswith('.java'):
                full = os.path.join(dirpath, n)
                rel = os.path.relpath(full, os.path.join(src, pkg))
                with open(full) as f:
                    code = f.read().rstrip('\n')
                files.append({'path': rel, 'code': code, **({'about': about[rel], 'key': True} if rel in about else {})})
    assert all(any(f['path'] == k for f in files) for k in order), slug
    files.sort(key=lambda f: (order.index(f['path']) if f['path'] in order else 99, f['path'].count('/') == 0, f['path']))
    return {'language': 'Java', 'run': f'javac -d out $(find src -name "*.java") && java -cp out {pkg}.Main', 'files': files}
