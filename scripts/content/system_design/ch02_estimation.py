"""Chapter 2: Back-of-the-envelope Estimation (concept chapter)."""
from sdlib import Steps, diagram, mp, text, save_chapter, write_catalog

# ---------------------------------------------------------------- diagram 1: powers of two
S1 = Steps()
units = [(10, 'KB', 'thousand'), (20, 'MB', 'million'), (30, 'GB', 'billion'), (40, 'TB', 'trillion'), (50, 'PB', 'quadrillion')]
rows = []
S1.add('Data sizes grow in powers of two. Each step of 10 in the exponent is ×1,024, close enough to ×1,000.', text('rule of thumb', '2^10 = 1,024 ≈ 10^3'))
for e, u, word in units:
    rows.append((f'2^{e}', f'≈ 1 {word} bytes = 1 {u}'))
    S1.add(f'2^{e} = {2 ** e:,} ≈ one {word}: a {u}.', mp('powers of two', rows, {f'2^{e}': 'active'}), exponent=e)
S1.add('Trick: count zeros. 1 billion (10^9) bytes is a GB, so 5 billion 200-byte rows ≈ 1 TB.',
       mp('powers of two', rows), text('example', '5 × 10^9 rows × 200 B = 10^12 B ≈ 1 TB'))
d_pow = diagram('powers', 'Powers of two', '2^10 … 2^50', S1)

# ---------------------------------------------------------------- diagram 2: latency ladder (orders of magnitude)
ladder = [('CPU cache hit', '~1 ns'), ('main memory read', '~100 ns'), ('send 1 KB on a fast LAN', '~1 µs'),
          ('read 1 MB from memory', '~10s of µs'), ('SSD random read', '~100 µs'), ('round trip in one data centre', '~0.5 ms'),
          ('read 1 MB from SSD', '~1 ms'), ('disk seek (spinning)', '~10 ms'), ('round trip across a continent', '~100 ms')]
S2 = Steps()
S2.add('Rough costs, fastest first; neighbouring lines are anywhere from 2× to 100× apart. Learn the order of magnitude, not exact numbers.', text('scale', '1 ns → 1 µs → 1 ms: each step is 1,000×'))
shown = []
for name, t in ladder:
    shown.append((name, t))
    S2.add(f'{name[0].upper() + name[1:]}: {t}.', mp('latency, fast → slow', shown, {name: 'active'}))
S2.add('Takeaways: memory is fast, disk seeks are slow, cross-region round trips are slowest. Cache in memory, read disks sequentially, compress before sending far.',
       mp('latency, fast → slow', shown, {'main memory read': 'good', 'disk seek (spinning)': 'bad', 'round trip across a continent': 'bad'}))
d_lat = diagram('latency', 'Latency ladder', 'nanoseconds → milliseconds', S2)

# ---------------------------------------------------------------- diagram 3: worked estimate (our own numbers)
DAU = 200_000_000
UPLOADS = 0.5          # photos per user per day
VIEWS = 30             # photo views per user per day
PHOTO_KB = 300
YEARS = 5
REPL = 3
SEC = 86_400
w_qps = DAU * UPLOADS / SEC
r_qps = DAU * VIEWS / SEC
peak = 2
daily_tb = DAU * UPLOADS * PHOTO_KB * 1e3 / 1e12
total_pb = daily_tb * 365 * YEARS / 1e3
total_rep = total_pb * REPL
egress_gbps = r_qps * PHOTO_KB * 1e3 * 8 / 1e9
S3 = Steps()
assume = [('daily active users', f'{DAU // 1_000_000}M'), ('uploads / user / day', UPLOADS), ('views / user / day', VIEWS),
          ('photo size', f'{PHOTO_KB} KB'), ('keep for', f'{YEARS} years'), ('copies', REPL)]
S3.add('A photo-sharing app. Write the assumptions down first; the interviewer can then correct any of them.', mp('assumptions', assume))
S3.add(f'Write QPS = {DAU // 1_000_000}M × {UPLOADS} / 86,400 s ≈ {w_qps:,.0f}/s. Peak ≈ {peak}× → {w_qps * peak:,.0f}/s.',
       mp('assumptions', assume, {'uploads / user / day': 'active'}), write_qps=f'{w_qps:,.0f}')
S3.add(f'Read QPS = {DAU // 1_000_000}M × {VIEWS} / 86,400 ≈ {r_qps:,.0f}/s: {VIEWS / UPLOADS:.0f}× the writes, so plan caches and a CDN.',
       mp('assumptions', assume, {'views / user / day': 'active'}), read_qps=f'{r_qps:,.0f}')
S3.add(f'New storage per day = {DAU * UPLOADS / 1e6:.0f}M photos × {PHOTO_KB} KB ≈ {daily_tb:.0f} TB.',
       mp('assumptions', assume, {'photo size': 'active'}), per_day=f'{daily_tb:.0f} TB')
S3.add(f'Over {YEARS} years: {daily_tb:.0f} TB × 365 × {YEARS} ≈ {total_pb:.0f} PB, × {REPL} copies ≈ {total_rep:.0f} PB.',
       mp('assumptions', assume, {'keep for': 'active', 'copies': 'active'}), total=f'{total_rep:.0f} PB')
S3.add(f'Outgoing bandwidth ≈ {r_qps:,.0f} views/s × {PHOTO_KB} KB ≈ {egress_gbps:,.0f} Gbit/s, which is why the CDN carries the photos.',
       mp('results', [('write QPS', f'{w_qps:,.0f} (peak {w_qps * peak:,.0f})'), ('read QPS', f'{r_qps:,.0f}'),
                      ('storage / day', f'{daily_tb:.0f} TB'), (f'{YEARS}-year storage', f'≈ {total_rep:.0f} PB with copies'),
                      ('egress', f'≈ {egress_gbps:,.0f} Gbit/s')]))
d_est = diagram('estimate', 'A worked estimate', f'{DAU // 1_000_000}M daily users sharing photos', S3)

# ---------------------------------------------------------------- diagram 4: availability nines
S4 = Steps()
rows = []
S4.add('Availability is the share of time a service works. Each extra 9 cuts allowed downtime by 10×.', text('one year', '365 × 24 × 60 ≈ 525,600 minutes'))
for nines, pct in [(2, 99.0), (3, 99.9), (4, 99.99), (5, 99.999)]:
    mins = (1 - pct / 100) * 365 * 24 * 60
    shown_t = f'{mins / 60 / 24:.2f} days' if mins > 1440 else f'{mins / 60:.1f} hours' if mins > 120 else f'{mins:.1f} minutes'
    rows.append((f'{pct}%', shown_t))
    S4.add(f'{pct}% ({nines} nines) allows about {shown_t} of downtime a year.', mp('downtime allowed per year', rows, {f'{pct}%': 'active'}), nines=nines)
S4.add('Chained services multiply: two 99.9% services in series give about 99.8%. Redundancy raises it; dependencies lower it.',
       mp('downtime allowed per year', rows), text('series', '0.999 × 0.999 ≈ 0.998'))
d_nines = diagram('nines', 'Availability in nines', '99% → 99.999%', S4)

chapter = {
    'slug': 'estimation', 'title': 'Back-of-the-envelope Estimation', 'kind': 'concept',
    'blurb': 'Quick, rounded maths for QPS, storage, bandwidth and availability, so a design is sized before it is drawn.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'Why estimate', 'body': ['A few minutes of rough maths tells you whether you need one database or a hundred, and which part of the design deserves attention.']},
        {'heading': 'Tools to know by heart',
         'bullets': ['Powers of two: 2^10 ≈ thousand (KB), 2^20 ≈ million (MB), 2^30 ≈ billion (GB), 2^40 ≈ trillion (TB), 2^50 (PB).',
                     'A day has ~86,400 s ≈ 10^5 s, so 1 million requests a day ≈ 12/s.',
                     'Latency orders: memory ~100 ns, SSD read ~100 µs, same-DC round trip ~0.5 ms, cross-continent ~100 ms.',
                     'Availability: 99.9% ≈ 8.8 h of downtime a year; 99.99% ≈ 53 min.']},
        {'heading': 'The usual recipe',
         'bullets': ['State assumptions (users, actions per user, object size, retention).', 'QPS = daily actions ÷ 86,400; peak ≈ 2–3× average.',
                     'Storage = daily new data × retention × copies.', 'Bandwidth = QPS × object size.', 'Servers = peak QPS ÷ QPS one server handles.']},
        {'heading': 'Habits', 'bullets': ['Round aggressively (99,987 ≈ 100,000).', 'Write assumptions and units down.', 'Sanity-check the result against something you know.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Map 2^10, 2^20, 2^30, 2^40 and 2^50 to everyday sizes.',
         'a': 'About a thousand (KB), a million (MB), a billion (GB), a trillion (TB), a quadrillion (PB).', 'diagram': 'powers'},
        {'id': 'c02', 'q': 'How do you turn "X actions per day" into requests per second?',
         'a': 'Divide by ~86,400 (round to 10^5). 1 million a day ≈ 12 per second; 1 billion a day ≈ 12,000 per second.',
         'bullets': ['Then multiply by 2–3 for peak traffic.']},
        {'id': 'c03', 'q': 'Roughly how slow is memory vs SSD vs a network round trip?',
         'a': 'Memory read ~100 ns; SSD random read ~100 µs (1,000× slower); same-DC round trip ~0.5 ms; cross-continent ~100 ms.',
         'bullets': ['Each tier is roughly 10–1000× the one before; know the order, not the digit.'], 'diagram': 'latency'},
        {'id': 'c04', 'q': 'Which design habits follow from the latency ladder?',
         'a': 'Keep hot data in memory, avoid disk seeks (read sequentially), compress before sending over slow links, and avoid cross-region round trips on the request path.', 'diagram': 'latency'},
        {'id': 'c05', 'q': 'What does "four nines" mean in downtime?',
         'a': '99.99% availability ≈ 53 minutes of downtime a year (99.9% ≈ 8.8 hours; 99.999% ≈ 5 minutes).', 'diagram': 'nines'},
        {'id': 'c06', 'q': 'Two services, each 99.9% available, must both work for a request. What is the combined availability?',
         'a': 'Multiply: 0.999 × 0.999 ≈ 0.998 (99.8%). Dependencies in series lower availability; redundant copies in parallel raise it.', 'diagram': 'nines'},
        {'id': 'c07', 'q': 'How do you estimate storage for 5 years?',
         'a': 'New objects per day × average size × 365 × 5 × number of copies (often 3).',
         'bullets': ['Include metadata and indexes if they matter; round the answer.'], 'diagram': 'estimate'},
        {'id': 'c08', 'q': 'How do you estimate how many servers you need?',
         'a': 'Peak QPS ÷ QPS one server can handle, plus headroom (and at least one spare for failures).',
         'bullets': ['A typical web server handles hundreds to a few thousand simple requests per second.']},
        {'id': 'c09', 'q': 'How do you size a cache?',
         'a': 'Assume a small share of items gets most traffic (for example 20% of daily reads) and cache that working set: daily reads × 20% × item size.'},
        {'id': 'c10', 'q': 'What makes a good estimate in an interview?',
         'a': 'Stated assumptions, round numbers, units on every figure, and a quick sanity check. The process matters more than the exact result.', 'diagram': 'estimate'},
    ],
    'diagrams': [d_pow, d_lat, d_est, d_nines],
}

write_catalog()
save_chapter(chapter)
