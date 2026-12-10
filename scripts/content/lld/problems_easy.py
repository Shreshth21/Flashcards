"""LLD problems, Easy. Imported by build.py."""
from lldlib import C, R, classes, diagram, problem

# ---------------------------------------------------------------- Tic-tac-toe
problem(
    'tic-tac-toe',
    'Two players, an N×N board, a win check in O(1) per move, and a bot that slots in for a human.',
    [
        ('Is the board always 3×3, or N×N?', 'N×N rules out hard-coded win lines: you need counters per row and column.'),
        ('How many players, and can a bot play?', 'A bot means Player is an interface, with Human and Bot behind it.'),
        ('Is a win a full line, or K in a row?', 'K in a row on a big board changes the win check from counters to counting out from the last move.'),
        ('Is undo needed?', 'Undo means each move is an object (Command) you can reverse.'),
        ('Console only, or a UI later?', 'Keep the game logic free of printing so a UI or tests can reuse it.'),
    ],
    'Two players take turns placing their mark on an N×N board. The first to fill a row, a column or a diagonal wins; a full board with no winner is a draw.',
    [
        'Game: the players, whose turn it is, and the status (in progress, won, draw).',
        'Board: the cells; validates and places a move.',
        'Player (interface) with HumanPlayer and BotPlayer: each returns its next Move.',
        'Move: row, column and mark.',
        'WinChecker: counters per row, column and both diagonals.',
    ],
    [
        'Win check in O(1): add +1 for X and −1 for O to the move\'s row, column and diagonals; a counter at ±N is a win.',
        'Player is an interface, so a bot replaces a human without touching Game (Strategy).',
        'Board validates moves; Game owns turns and status. Neither prints anything.',
        'Moves are kept on a stack, so undo pops one and reverses its counters.',
    ],
    ['N×N with K in a row.', 'Undo the last move.', 'A bot that never loses (minimax).', 'Replay a saved game.'],
    [
        ('Tic-tac-toe: which classes do you start with, and who owns what?', 'Game owns turn order and status; Board owns the cells and validates a move; a Player (human or bot) chooses the move; WinChecker decides whether it won.',
         {'diagram': 'classes'}),
        ('Tic-tac-toe on an N×N board: how do you check for a win in O(1) after each move?', 'Keep a counter for each row, each column and both diagonals. Add +1 for X or −1 for O to the move\'s row and column (and a diagonal if it is on one). A counter reaching +N or −N is a win.',
         {'bullets': ['No rescanning of the board.', 'A cell is on the anti-diagonal when row + col == N − 1.']}),
        ('Tic-tac-toe: how do you let a bot replace a human without changing Game?', 'Player is an interface with nextMove(board). HumanPlayer reads input and BotPlayer computes a move; Game only ever calls nextMove.'),
        ('Tic-tac-toe: how would you add undo?', 'Record each move as a Move object on a stack. Undo pops it, clears the cell, reverses its counters and hands the turn back.'),
        ('Tic-tac-toe: the rule becomes "K in a row" on a 15×15 board. What changes?', 'Counters only work for full lines. After each move, count matching marks outward from it in four directions (row, column, two diagonals); K or more in one direction is a win. O(K) per move.'),
        ('Tic-tac-toe: why should Board and Game never print?', 'Single responsibility: the same logic then runs under a console, a web UI or tests. A separate renderer reads the board and draws it.'),
    ],
    [diagram('classes', 'Classes', 'Game holds the board and two players; WinChecker keeps the counters. Human and Bot are interchangeable players.', classes('tic-tac-toe', [
        [C('game', 'Game', f=['board, players', 'turn, status'], m=['play()']),
         C('win', 'WinChecker', f=['rows[], cols[]', 'diag, anti'], m=['record(move)'])],
        [C('board', 'Board', f=['cells[n][n]'], m=['place(move)', 'isFull()']),
         C('player', 'Player', 'interface', m=['nextMove(board)'])],
        [C('move', 'Move', f=['row, col, mark']),
         C('human', 'HumanPlayer', m=['nextMove(b)']),
         C('bot', 'BotPlayer', m=['nextMove(b)'])],
    ], [
        R('game', 'win', 'uses'), R('game', 'board', 'has'), R('game', 'player', 'has', '2'),
        R('board', 'move', 'uses'), R('human', 'player', 'implements'), R('bot', 'player', 'implements'),
    ]))],
    {'strategy': 'HumanPlayer and BotPlayer are interchangeable ways to pick a move.',
     'command': 'Each Move is kept so undo can reverse it.',
     'srp': 'Board, Game and WinChecker each do one job; none prints.'},
    minutes=4,
)

# ---------------------------------------------------------------- Snake and ladder
problem(
    'snake-and-ladder',
    'A board of jumps, a queue of players, and dice you can fake in tests.',
    [
        ('How big is the board, and are snakes and ladders fixed or configurable?', 'Configurable means the board is built from a map of jumps, not hard-coded.'),
        ('How many players, and how many dice?', 'Makes Dice an interface: two dice or a loaded die is a new class.'),
        ('What happens when a roll overshoots the last square?', 'Decides the move rule: stay put, or bounce back.'),
        ('Does a six give another turn?', 'Tells you the turn rule may need to change.'),
        ('Does the game stop at the first winner, or rank everyone?', 'Ranking means finished players leave the turn queue and the game goes on.'),
    ],
    'Players take turns rolling a die and moving forward. Landing on a snake\'s head sends you down to its tail; landing at the foot of a ladder takes you up. The first to land exactly on the last square wins.',
    [
        'Game: a queue of players and the dice; runs the turns.',
        'Board: its size and one map of jumps (start square → end square).',
        'Player: name and position.',
        'Dice (interface) with RandomDice, and FixedDice for tests.',
    ],
    [
        'Snakes and ladders are one Map<Integer, Integer>: both just move you from one square to another.',
        'Players sit in a queue: poll, roll, move, offer back. A finished player goes to the rankings instead.',
        'Dice is passed into Game, so tests use a FixedDice with a known sequence (dependency inversion).',
        'The board is checked when built: jumps stay on the board, none starts on the last square, no two share a start, no loops.',
    ],
    ['Two dice, or a six gives another turn.', 'Rank every player, not just the winner.', 'Special squares (skip a turn).', 'Save and resume a game.'],
    [
        ('Snake and ladder: which classes do you need?', 'Game (player queue, dice), Board (size and a map of jumps), Player (name, position) and a Dice interface.',
         {'diagram': 'classes'}),
        ('Snake and ladder: why one Map<Integer, Integer> instead of Snake and Ladder classes?', 'Both only move a player from one square to another. One jumps map keeps the board simple; a snake is just a jump whose end is below its start.',
         {'bullets': ['If jumps gain behaviour later (a snake that also skips your turn), make Jump an object then.']}),
        ('Snake and ladder: how do you test a game whose dice are random?', 'Dice is an interface passed into Game. Tests pass a FixedDice that returns a scripted sequence, so every move is known.'),
        ('Snake and ladder: how do turns work, and how does the game go on after someone wins?', 'Players sit in a queue. Each turn: poll, roll, move, then offer them back unless they finished; finished players go to a rankings list.'),
        ('Snake and ladder: what should the board check when it is built?', 'Every jump starts and ends on the board, none starts on the last square, no two jumps start on the same square, and following jumps can never loop forever.'),
        ('Snake and ladder: a roll overshoots 100. Where does that rule live?', 'In one place (a MoveRule, or a method on Board). Commonly the player stays put; a "bounce back" variant is then a one-place change.'),
    ],
    [diagram('classes', 'Classes', 'Game runs turns over a queue of players. The board is a size plus one map of jumps. Dice can be swapped.', classes('snake and ladder', [
        [C('game', 'Game', f=['players (queue)', 'dice'], m=['play()']),
         C('board', 'Board', f=['size', 'jumps: from → to'], m=['next(pos, roll)'])],
        [C('player', 'Player', f=['name', 'position']),
         C('dice', 'Dice', 'interface', m=['roll()'])],
        [C('random', 'RandomDice', m=['roll()']),
         C('fixed', 'FixedDice', f=['scripted rolls'], m=['roll()'])],
    ], [
        R('game', 'board', 'has'), R('game', 'player', 'has', '2..*'), R('game', 'dice', 'uses'),
        R('random', 'dice', 'implements'), R('fixed', 'dice', 'implements'),
    ]))],
    {'dip': 'Game is given a Dice, so tests pass a FixedDice.',
     'srp': 'Board knows squares and jumps; Game knows turns.'},
    minutes=4,
)

# ---------------------------------------------------------------- LRU cache
problem(
    'lru-cache',
    'A hash map plus a doubly linked list for O(1) get and put, and why even get needs the lock.',
    [
        ('What should get and put cost?', 'O(1) for both rules out sorting: you need a hash map plus a linked list.'),
        ('Is capacity a number of entries, or bytes?', 'Bytes means each entry carries its size, and one put may evict several.'),
        ('Will many threads use it at once?', 'Then even get changes the order, so it needs a lock (or shards).'),
        ('Might eviction change later: LFU, time to live?', 'Puts eviction behind an EvictionPolicy interface.'),
        ('What does get return for a missing key?', 'null, Optional or an exception: agree once and stick to it.'),
    ],
    'A key-value cache with a fixed capacity. get and put run in O(1). When the cache is full, put evicts the entry used least recently.',
    [
        'LRUCache<K, V>: capacity, a map from key to node, and the list.',
        'Node: key, value, prev, next.',
        'DoublyLinkedList: head and tail sentinels; addFirst, remove, removeLast.',
    ],
    [
        'A HashMap gives O(1) lookup; the doubly linked list keeps usage order with O(1) move and remove.',
        'Most recent at the head, least recent at the tail: get moves a node to the head; put adds there and evicts the tail when over capacity.',
        'Head and tail are dummy nodes, so inserts and removes have no special cases.',
        'A node stores its key, so evicting the tail can also remove it from the map.',
        'Thread safety: one lock around get and put, because get also reorders the list.',
    ],
    ['Make it fast under many threads (shards).', 'Add a time to live per entry.', 'Switch to LFU.', 'Cap by bytes, not entries.'],
    [
        ('LRU cache: which two structures give O(1) get and put, and what does each do?', 'A HashMap from key to node for lookup, and a doubly linked list in usage order for O(1) move-to-front and remove-last.',
         {'diagram': 'classes'}),
        ('LRU cache: why does each list node store its key?', 'When you evict the tail node you must also remove it from the map, and the map is keyed by key.'),
        ('LRU cache: why use dummy head and tail nodes?', 'Every real node then always has a prev and a next, so insert and remove need no special cases for an empty list or the ends.'),
        ('LRU cache: why doesn\'t a read-write lock help?', 'get is not read-only: it moves the node to the front. Both get and put change the list, so both need the same exclusive lock.',
         {'bullets': ['Under heavy load, split into N shards by key hash, each with its own lock.']}),
        ('LRU cache: walk through put on a full cache.', 'If the key exists, update its value and move it to the head. Otherwise remove the tail node and its map entry, then add the new node at the head and put it in the map.'),
        ('LRU cache: how would you switch eviction to LFU later?', 'Put eviction behind an EvictionPolicy (onAccess, onInsert, evict). LFU keeps a map from frequency to a list of nodes plus the current minimum frequency.',
         {'bullets': ['In Java, LinkedHashMap with accessOrder = true and removeEldestEntry gives LRU in a few lines. Mention it, then build it by hand if asked.']}),
    ],
    [diagram('classes', 'Classes', 'The map finds a node in O(1); the list keeps nodes in usage order, most recent first.', classes('LRU cache', [
        [C('cache', 'LRUCache<K, V>', f=['capacity', 'map: K → Node'], m=['get(k)', 'put(k, v)']),
         C('list', 'DoublyLinkedList', f=['head, tail'], m=['addFirst(n)', 'remove(n)', 'removeLast()'])],
        [C('node', 'Node', f=['key, value', 'prev, next'])],
    ], [
        R('cache', 'list', 'has'), R('cache', 'node', 'uses', 'map'), R('list', 'node', 'has', '0..*'),
    ]))],
    {'strategy': 'Eviction can sit behind an EvictionPolicy to switch LRU for LFU.',
     'locks': 'get and put share one lock, because get also reorders the list.'},
    minutes=4,
)

# ---------------------------------------------------------------- Vending machine
problem(
    'vending-machine',
    'Idle, has money, dispensing: a textbook State machine, with money in paise and change you might not be able to give.',
    [
        ('Which coins and notes does it take, and does it give change?', 'Change means tracking coin counts, and refusing a sale you can\'t make change for.'),
        ('Pay first, or choose the product first?', 'Sets the order of the states.'),
        ('Can the user cancel half-way?', 'Every state then needs a cancel path that refunds what was put in.'),
        ('Who refills stock and cash: is there an admin mode?', 'Admin is another state with its own allowed actions.'),
        ('What if the product is sold out, or the money is short?', 'Define the error path in each state up front.'),
    ],
    'Insert money, choose a product, and get the product plus change. An action that makes no sense right now (choosing before paying, say) is refused.',
    [
        'VendingMachine: the current state, the inventory, the balance inserted.',
        'State (interface): insert, select, cancel, dispense.',
        'Idle, HasMoney, Dispensing: one class per state.',
        'Inventory: product and count per slot.',
        'Coin (enum) with its value in paise; a change box with coin counts.',
    ],
    [
        'State pattern: each state class implements every action, allowing the valid ones and refusing the rest. No switch on a status field.',
        'States move the machine on: HasMoney.select() checks price and stock, then sets Dispensing.',
        'Money is a long in paise, never a double.',
        'Change is greedy, largest coin first; if it can\'t be made, refuse the sale and refund.',
        'Inventory and the change box are their own classes; states only coordinate (SRP).',
    ],
    ['Pay by card or UPI.', 'An admin refill mode.', 'Out of service.', 'Sales reports.'],
    [
        ('Vending machine: what are the states, and what moves it between them?', 'Idle → insert money → HasMoney → select a product that is in stock and paid for → Dispensing → done → Idle. Cancel in HasMoney refunds and goes back to Idle.',
         {'diagram': 'classes'}),
        ('Vending machine: why State classes instead of a status enum and a switch?', 'With a switch, every action repeats the same switch and a new state means editing all of them. With State, each state is one class that says what every action means there.'),
        ('Vending machine: where does the "choose before paying" check live?', 'In Idle.select(): it refuses and asks for money first. Each state guards its own actions.'),
        ('Vending machine: why keep money as a long in paise?', 'A double can\'t hold 0.1 exactly, so totals drift. Whole paise are exact.'),
        ('Vending machine: how do you give change, and what if you can\'t?', 'Greedy: hand out the largest coin that fits from the coins in the machine, again and again. If anything is left over, cancel the sale and refund before dispensing.',
         {'bullets': ['Greedy always works for ₹1, 2, 5, 10 when every coin is in stock. With the machine\'s real counts it can miss: ₹6 from one ₹5 and three ₹2 (no ₹1) fails greedily, but 2 + 2 + 2 works. Fall back to a small search over the counts (or DP for odd coin sets).']}),
        ('Vending machine: is this State or Strategy, and why?', 'State: the machine changes its own behaviour as it moves through the steps. Nobody outside picks the behaviour.'),
    ],
    [diagram('classes', 'Classes', 'The machine holds its current state; each state class decides what insert, select and cancel mean right now.', classes('vending machine', [
        [C('vm', 'VendingMachine', f=['state, balance'], m=['insert(coin)', 'select(slot)', 'cancel()']),
         C('inv', 'Inventory', f=['slot → product', 'slot → count'], m=['take(slot)'])],
        [C('state', 'State', 'interface', m=['insert(coin)', 'select(slot)', 'cancel()'])],
        [C('idle', 'Idle', m=['insert(coin)']),
         C('hasmoney', 'HasMoney', m=['select(slot)', 'cancel()']),
         C('disp', 'Dispensing', m=['dispense()'])],
    ], [
        R('vm', 'state', 'has', 'current'), R('vm', 'inv', 'has'),
        R('idle', 'state', 'implements'), R('hasmoney', 'state', 'implements'), R('disp', 'state', 'implements'),
    ]))],
    {'state': 'Idle, HasMoney and Dispensing each decide what every action means.',
     'srp': 'Inventory and the change box are separate from the state logic.'},
)

# ---------------------------------------------------------------- Logging framework
problem(
    'logging-framework',
    'Levels that filter early, appenders that can be swapped, and a queue so logging never slows the caller.',
    [
        ('Which levels, and can the level change while running?', 'Levels filter messages; a runtime change means the threshold is read on every call.'),
        ('Where do logs go: console, file, a remote server? Several at once?', 'Each destination is an Appender; several at once means a list of them.'),
        ('Which format: plain text or JSON?', 'Formatting is its own Formatter, so one appender can write either.'),
        ('May logging slow down the request?', 'If not, write through a queue and a background thread.'),
        ('Different levels per class or package?', 'Leads to named loggers that inherit settings from a parent.'),
    ],
    'A library apps call to log messages at a level. Messages below the configured level are dropped; the rest are formatted and written to one or more destinations.',
    [
        'Logger: a name, a level and its appenders; debug, info, warn, error.',
        'LogLevel (enum), ordered: DEBUG < INFO < WARN < ERROR.',
        'LogMessage: time, level, logger name, text, thread.',
        'Appender (interface): ConsoleAppender, FileAppender.',
        'Formatter (interface): plain text or JSON.',
        'LoggerFactory: one Logger per name, cached.',
    ],
    [
        'Filter first: below the threshold, return before building the message, so disabled logs cost almost nothing.',
        'Each appender has its own formatter and may have its own minimum level.',
        'Appenders sit behind an interface: adding Kafka is a new class (Strategy, open/closed).',
        'Async: callers put messages on a bounded BlockingQueue; one worker thread writes them out.',
        'Loggers come from a factory that keeps one per name.',
    ],
    ['Rotate files by size or by day.', 'Never lose ERROR lines in async mode.', 'Per-package levels.', 'A request id on every line.'],
    [
        ('Logging framework: which pieces are there, and what does each do?', 'Logger filters by level and hands a LogMessage to its Appenders. Each Appender writes to one place using its Formatter. LoggerFactory hands out one Logger per name.',
         {'diagram': 'classes'}),
        ('Logging framework: how do levels filter, and why check before building the message?', 'Levels are ordered (DEBUG < INFO < WARN < ERROR). If a message\'s level is below the logger\'s, return at once, so disabled debug lines cost almost nothing.'),
        ('Logging framework: how do you add Kafka as a destination?', 'Write a KafkaAppender that implements Appender and add it in config. Logger doesn\'t change.'),
        ('Logging framework: how do you stop logging from slowing the request thread?', 'Put messages on a bounded BlockingQueue and return. A background thread takes them and writes them to the appenders (producer-consumer).',
         {'followUp': ('The queue is full. Now what?', 'Choose: block the caller (nothing lost), or drop DEBUG and INFO but keep ERROR. On shutdown, drain the queue before exiting.')}),
        ('Logging framework: where does chain of responsibility fit?', 'Loggers form a chain of parents (com.app.db → com.app → root). A message goes to its logger\'s appenders, then on up to the parent\'s, unless that is switched off.'),
        ('Logging framework: should the logger be a singleton?', 'The factory or config is usually one shared instance; loggers are one per name, cached by the factory. Either way, keep it thread-safe.'),
    ],
    [diagram('classes', 'Classes', 'The factory hands out loggers. A logger filters by level and passes each message to its appenders, which format and write it.', classes('logging framework', [
        [C('factory', 'LoggerFactory', m=['get(name)']),
         C('logger', 'Logger', f=['name, level'], m=['info(msg)', 'error(msg)'])],
        [C('appender', 'Appender', 'interface', m=['append(msg)']),
         C('formatter', 'Formatter', 'interface', m=['format(msg)'])],
        [C('console', 'ConsoleAppender', m=['append(msg)']),
         C('file', 'FileAppender', f=['path'], m=['append(msg)'])],
    ], [
        R('factory', 'logger', 'uses'), R('logger', 'appender', 'has', '1..*'), R('appender', 'formatter', 'has'),
        R('console', 'appender', 'implements'), R('file', 'appender', 'implements'),
    ]))],
    {'strategy': 'Appenders and formatters are swappable behind interfaces.',
     'chain-of-responsibility': 'A message passes up from a logger to its parents.',
     'singleton': 'The logger factory is one shared instance.',
     'producer-consumer': 'Async logging: callers enqueue, one thread writes.'},
)

# ---------------------------------------------------------------- Rate limiter
problem(
    'rate-limiter',
    'A token bucket per client, refilled lazily, with a clock you can fake.',
    [
        ('Limit per user, per IP or per API key?', 'Sets the key for the map of buckets.'),
        ('Allow short bursts, or a strict even rate?', 'Bursts suit a token bucket; a strict rate suits a leaky bucket or a sliding window.'),
        ('One server, or many?', 'Many means shared state (Redis). In a machine-coding round, say so and keep it in memory.'),
        ('What happens to a rejected request: an error, or wait?', 'Return false (HTTP 429) or block until a token is free.'),
        ('Different limits per plan?', 'Limits come from config per client, not constants.'),
    ],
    'For every request, decide whether its client is still within its allowance (say 10 requests a second) and reject the rest.',
    [
        'RateLimiter (interface): allow(clientId).',
        'TokenBucketLimiter and SlidingWindowLimiter.',
        'Bucket: tokens and the last refill time.',
        'Clock (interface): now(); a fake in tests.',
        'LimitConfig: capacity and refill rate per client or plan.',
    ],
    [
        'Token bucket with capacity C and refill R a second. On each call: tokens = min(C, tokens + elapsed × R); allow if tokens ≥ 1, then take one.',
        'Refill lazily on each call: no timer thread.',
        'Buckets live in a ConcurrentHashMap keyed by client, created with computeIfAbsent.',
        'Refill-and-take runs under the bucket\'s own lock, so clients never wait for each other.',
        'Time comes from an injected Clock, so tests move time by hand.',
    ],
    ['Sliding window log vs counter.', 'Shared across servers with Redis.', 'Different limits per plan.', 'Remove idle buckets.'],
    [
        ('Rate limiter: which classes and interfaces do you need?', 'A RateLimiter interface with allow(clientId). TokenBucketLimiter keeps a Bucket per client in a ConcurrentHashMap and reads time from an injected Clock.',
         {'diagram': 'classes'}),
        ('Rate limiter: how does a token bucket decide, and why refill lazily?', 'On each request, add elapsed time × rate tokens (capped at capacity), then allow if there is at least one and take it. Lazy refill needs no timer thread.'),
        ('Rate limiter: what is the weakness of a fixed window counter?', 'A burst at the end of one window and another at the start of the next lets up to twice the limit through within one second.',
         {'bullets': ['Sliding window counter: weight the previous window\'s count by how much of it still overlaps.']}),
        ('Rate limiter: how do you make it thread-safe without one global lock?', 'A ConcurrentHashMap for the buckets, and a lock per bucket around refill-and-take. Different clients never wait for each other.'),
        ('Rate limiter: how do you test it without sleeping?', 'Inject a Clock. Tests use a FakeClock they move forward by hand.'),
        ('Rate limiter: token bucket vs leaky bucket?', 'Token bucket allows bursts up to its capacity, then a steady rate. Leaky bucket queues requests and lets them out at a fixed rate: smooth output, but bursts wait.'),
    ],
    [diagram('classes', 'Classes', 'Callers see one RateLimiter. The token bucket version keeps a Bucket per client and reads time from a Clock.', classes('rate limiter', [
        [C('rl', 'RateLimiter', 'interface', m=['allow(clientId)'])],
        [C('tb', 'TokenBucketLimiter', f=['buckets: id → Bucket', 'config'], m=['allow(clientId)']),
         C('sw', 'SlidingWindowLimiter', f=['logs: id → times'], m=['allow(clientId)'])],
        [C('bucket', 'Bucket', f=['tokens', 'lastRefill'], m=['tryTake(now)']),
         C('clock', 'Clock', 'interface', m=['now()'])],
    ], [
        R('tb', 'rl', 'implements'), R('sw', 'rl', 'implements'), R('tb', 'bucket', 'has', '0..*'), R('tb', 'clock', 'uses'),
    ]))],
    {'strategy': 'Token bucket and sliding window sit behind one RateLimiter interface.',
     'dip': 'A Clock is passed in, so tests control time.',
     'locks': 'One lock per bucket for refill-and-take.'},
    minutes=4,
)
