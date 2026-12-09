"""Chapter 28: Design a Stock Exchange (design chapter). Volume 2."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
SYMBOLS = 100
ORDERS_DAY = 1_000_000_000
HOURS = 6.5
avg_qps = ORDERS_DAY / (HOURS * 3600)
PEAK = 5
peak_qps = avg_qps * PEAK

# a real price-time matching run
asks = [[100, 60, 'S1'], [101, 80, 'S2']]   # price, qty, id (lowest price first)
buy_px, buy_qty = 101, 100
trades = []
qty = buy_qty
for a in asks:
    if qty == 0 or a[0] > buy_px:
        break
    take = min(qty, a[1])
    trades.append((a[2], a[0], take))
    a[1] -= take
    qty -= take
left = [(p, q) for p, q, _ in asks if q]
assert trades == [('S1', 100, 60), ('S2', 101, 40)] and left == [(101, 40)]

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: the trading path
N1 = [node('broker', 'Broker', L, 40, 'client'), node('gw', 'Client gateway', R, 40, w=124),
      node('om', 'Order manager', R, 150, w=124), node('seq', 'Sequencer', L, 150),
      node('me', 'Matching engine', L, 260, w=124), node('md', 'Market data', R, 260, w=124)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'broker', 'gw'), H(2, 'gw', 'om'), H(3, 'om', 'seq'), H(4, 'seq', 'me'), H(5, 'me', 'md'), H(6, 'om', 'gw', reply=True)],
          'an order\'s path',
          'A broker sends a buy order. Everything on this path runs on one server per symbol group, in memory, with no network hops between steps.',
          ['The broker sends "buy 100 TCS at ₹101" to the client gateway, which authenticates, rate-limits and validates it.',
           'The order manager runs risk checks (limits) and checks the wallet has the funds, then freezes them.',
           'The sequencer stamps it with a sequence number, so every order and every fill has one global order that can be replayed exactly.',
           'The matching engine matches it against the order book (price-time priority) and produces fills.',
           'Market data builds candlesticks and the order book view from the fills and publishes them to subscribers.',
           'Fills flow back through the order manager to the broker.'])
d_path = diagram('trading-path', 'The trading path', 'buy 100 at ₹101', S1)

# ---------------------------------------------------------------- diagram 2: matching
S2 = Steps()
S2.add('The order book for one symbol: sells (asks) sorted lowest price first, and earliest first at the same price.',
       mp('asks', [('₹100', '60 (S1)'), ('₹101', '80 (S2)')]))
S2.add(f'A buy for {buy_qty} at ₹{buy_px} arrives. The best ask, ₹100, is at or below its limit, so they trade.',
       mp('fills', [(f'{t[0]} @ ₹{t[1]}', t[2]) for t in trades[:1]], {f'{trades[0][0]} @ ₹{trades[0][1]}': 'good'}), text('buy left', buy_qty - trades[0][2]))
S2.add(f'Next best ask, ₹101: take {trades[1][2]} of its 80. The buy is filled. Trades happen at the resting order\'s price.',
       mp('fills', [(f'{t[0]} @ ₹{t[1]}', t[2]) for t in trades], {f'{trades[1][0]} @ ₹{trades[1][1]}': 'good'}), text('buy left', 0))
S2.add(f'The book now shows ₹{left[0][0]}: {left[0][1]} left. Matching is deterministic: replaying the same sequenced orders always gives the same fills, which is how a backup takes over.',
       mp('asks', [(f'₹{p}', q) for p, q in left]))
d_match = diagram('matching', 'Matching an order', 'buy 100 at ₹101', S2)

chapter = {
    'slug': 'stock-exchange', 'title': 'Design a Stock Exchange', 'kind': 'design',
    'blurb': 'Low-latency, fair and deterministic: gateway, risk checks, a sequencer, an in-memory matching engine and market data.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Brokers place and cancel limit orders; the exchange matches buyers and sellers, publishes market data in real time, and must be fast, fair, deterministic and never lose an order.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{SYMBOLS} symbols, {ORDERS_DAY / 1e9:.0f}B orders over a {HOURS}-hour day ≈ {avg_qps:,.0f} orders/s, ≈ {peak_qps:,.0f}/s at peak.',
                     'Latency target: microseconds to low milliseconds on the critical path.']},
        {'heading': 'The core design',
         'bullets': ['Client gateway → order manager (risk, funds) → sequencer → matching engine (order book per symbol) → fills back, and to market data.',
                     'The critical path lives on one server, in memory, connected by fast in-process queues (or memory-mapped files) instead of network calls.',
                     'Every event is sequenced and stored, so state can be rebuilt by replay.']},
        {'heading': 'Key decisions',
         'bullets': ['Determinism: the matching engine is a pure function of the sequenced input, so a hot backup fed the same events stays identical and can take over.',
                     'Single-threaded loops pinned to CPU cores avoid locks and context switches.', 'Fairness: everyone gets market data at the same time (multicast).']},
        {'heading': 'Beyond the basics',
         'bullets': ['Colocation for brokers, with equal cable lengths.', 'Market data: candlestick charts, levels of the order book.',
                     'Circuit breakers that halt trading in extreme moves.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Stock exchange: what is the critical path of an order?',
         'a': 'Client gateway → order manager (risk check, freeze funds) → sequencer → matching engine → fills back to the broker, and to market data.', 'diagram': 'trading-path'},
        {'id': 'c02', 'q': 'What does the sequencer do, and why is it essential?',
         'a': 'It gives every incoming order and every outgoing fill a sequence number. That single order makes processing deterministic, lets you replay events exactly, and detects gaps.'},
        {'id': 'c03', 'q': 'How does the matching engine match orders?',
         'a': 'Price-time priority: a buy matches the lowest asks at or below its price, earliest first at each price, trading at the resting order\'s price; leftovers rest on the book.', 'diagram': 'matching'},
        {'id': 'c04', 'q': 'How is the critical path made so fast?',
         'a': 'Everything runs on one server, in memory, without network hops: components talk through in-memory ring buffers or memory-mapped files, and single-threaded loops are pinned to CPU cores.'},
        {'id': 'c05', 'q': 'How does the exchange survive the matching engine\'s server failing?',
         'a': 'A hot-warm backup receives the same sequenced events and runs the same deterministic engine, so it has identical state and can take over at once. Raft can replicate the event log.'},
        {'id': 'c06', 'q': 'How do you keep the exchange fair to every broker?',
         'a': 'Publish market data to everyone at the same moment (multicast), process orders strictly in sequence, and offer colocation with equal network paths.'},
        {'id': 'c07', 'q': 'Why check funds in the order manager, before matching?',
         'a': 'So the matching engine never produces a trade that can\'t settle. Funds for an open buy order are frozen, then released or spent as it fills or is cancelled.'},
    ],
    'design': {
        'prompt': 'Design an electronic stock exchange.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What must it do, and how fast?',
             'bullets': ['Place and cancel limit orders; match; real-time market data; risk checks.', f'≈ {peak_qps:,.0f} orders/s at peak; very low, predictable latency; fair; never lose orders.']},
            {'title': 'Data model', 'prompt': 'What are the core objects?',
             'bullets': ['Order (id, side, price, quantity, status), execution/fill, order book per symbol, candlesticks.', 'An event store of every sequenced event.']},
            {'title': 'High-level design', 'prompt': 'Sketch the trading flow.',
             'bullets': ['Gateway → order manager → sequencer → matching engine → market data; reporter for settlement.'], 'diagram': 'trading-path'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Low latency on one server; mmap and ring buffers.', 'Determinism and hot-warm failover.', 'Fair market data.', 'Order book data structures.'],
             'diagram': 'matching'},
        ],
    },
    'diagrams': [d_path, d_match],
}

write_catalog()
save_chapter(chapter)
