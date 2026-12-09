"""Chapter 21: Design Ad Click Event Aggregation (design chapter). Volume 2."""
from collections import Counter
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
CLICKS_DAY = 1_000_000_000
PEAK = 5
EVENT_B = 100
avg_qps = CLICKS_DAY / 86_400
peak_qps = avg_qps * PEAK
raw_gb_day = CLICKS_DAY * EVENT_B / 1e9

# one-minute tumbling window, computed for real
EVENTS = [('ad1', '10:00:05'), ('ad2', '10:00:12'), ('ad1', '10:00:31'), ('ad3', '10:00:40'), ('ad1', '10:00:58'), ('ad2', '10:00:59')]
counts = Counter(a for a, _ in EVENTS)
top2 = counts.most_common(2)

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: the pipeline
N1 = [node('log', 'Log watcher', L, 40), node('q1', 'Kafka (raw clicks)', R, 40, w=136),
      node('agg', 'Aggregation service', R, 150, w=136), node('raw', 'Raw data DB', L, 150, 'db', w=112),
      node('q2', 'Kafka (results)', R, 260, w=124), node('aggdb', 'Aggregated DB', L, 260, 'db', w=124)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'log', 'q1'), H(2, 'raw', 'q1'), H(3, 'agg', 'q1'), H(4, 'agg', 'q2'), H(5, 'aggdb', 'q2')],
          'click to dashboard',
          'Every click is an event (ad_id, click time, user, IP). Advertisers want clicks per ad per minute, and the top 100 ads, within a few minutes.',
          ['Log watchers on the ad servers push click events into Kafka.',
           'All raw events are also stored as-is (Cassandra, or files in S3): the source of truth for replays and reconciliation.',
           'The aggregation service (Flink-style stream processing) reads clicks and counts them per ad per one-minute window.',
           'Results go to a second Kafka topic, which makes the step exactly-once-friendly (commit the result and the input offset together).',
           'A writer stores the counts in the aggregated database, which the query service reads for dashboards.'],
          extras={3: ([mp('ad_id → clicks (10:00–10:01)', counts.items())], {})})
d_pipe = diagram('pipeline', 'The aggregation pipeline', '1 billion clicks a day', S1)

# ---------------------------------------------------------------- diagram 2: windows and late events
S2 = Steps()
S2.add('A tumbling window cuts time into fixed, non-overlapping one-minute buckets. Count each ad\'s clicks per bucket.',
       arr([f'{a} {t[3:]}' for a, t in EVENTS], label='clicks in 10:00–10:01', indices=False))
S2.add(f'When the window closes, emit the counts and the top {len(top2)}.',
       mp('10:00–10:01', counts.items(), {top2[0][0]: 'good'}), text('top 2', ', '.join(f'{a} ({n})' for a, n in top2)))
S2.add('Use event time (when the click happened), not processing time (when it arrived), or a delayed batch lands in the wrong minute.',
       mp('a click from a phone that was offline', [('event time', '10:00:50'), ('arrives', '10:01:20'), ('counted in', '10:00 window')]))
S2.add('A watermark lets the window wait a little for stragglers (say 15 s) before closing. Events later than that are dropped here and fixed by the daily reconciliation.',
       arr(['10:00 window', '+15 s watermark', 'close & emit'], {1: 'compare'}, indices=False))
d_window = diagram('windows', 'Windows, event time and watermarks', 'one minute of clicks', S2)

chapter = {
    'slug': 'ad-click-aggregation', 'title': 'Design Ad Click Event Aggregation', 'kind': 'design',
    'blurb': 'Count a billion ad clicks a day per ad per minute: Kafka, stream processing with windows, exactly-once, and reconciliation.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Aggregate click events into clicks per ad per minute and the top N ads, for billing and dashboards. Numbers decide money, so they must be correct, even with late or duplicate events.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{CLICKS_DAY / 1e9:.0f}B clicks a day ≈ {avg_qps:,.0f} events/s, {PEAK}× at peak ≈ {peak_qps:,.0f}/s.',
                     f'~{EVENT_B} bytes each ≈ {raw_gb_day:,.0f} GB of raw events a day.']},
        {'heading': 'The core design',
         'bullets': ['Clicks → Kafka → stream aggregation (tumbling one-minute windows) → Kafka → aggregated DB → query service.',
                     'Keep raw events too, for replays, debugging and reconciliation.']},
        {'heading': 'Key decisions',
         'bullets': ['Event time with watermarks, not processing time.', 'Exactly-once: dedupe events by ID, and commit outputs and input offsets atomically.',
                     'Partition by ad_id so each ad\'s counts live on one aggregator; split hot ads across several.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Daily batch reconciliation against the raw data corrects late or lost events.', 'Lambda (stream + batch) vs Kappa (stream only, replay to fix).',
                     'Filtering (country, device) by pre-aggregating on those dimensions.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Ad click aggregation: sketch the pipeline.',
         'a': 'Clicks → Kafka → aggregation service counting per ad per minute → Kafka → aggregated DB → query service. Raw events are stored as well.', 'diagram': 'pipeline'},
        {'id': 'c02', 'q': 'Why keep the raw click events if you already store the counts?',
         'a': 'They are the source of truth: you can replay them after a bug, debug disputes with advertisers, and reconcile the counts with a daily batch job.'},
        {'id': 'c03', 'q': 'Event time vs processing time: which do you aggregate on?',
         'a': 'Event time (when the click happened). Processing time is simpler but puts delayed events in the wrong minute, which matters for billing.', 'diagram': 'windows'},
        {'id': 'c04', 'q': 'What is a watermark?',
         'a': 'How long a window waits for late events before closing (say 15 s past its end). Longer is more accurate but slower to report; anything later is fixed by reconciliation.', 'diagram': 'windows'},
        {'id': 'c05', 'q': 'Tumbling vs sliding windows?',
         'a': 'Tumbling: fixed, non-overlapping buckets (clicks per minute). Sliding: overlapping windows that move (top ads in the last 5 minutes, every minute).'},
        {'id': 'c06', 'q': 'How do you avoid counting a click twice after a crash?',
         'a': 'Exactly-once processing: save the aggregation result and the Kafka offset together atomically (transactions), and dedupe events by their ID.',
         'followUp': ('Why not just commit the offset first?', 'Then a crash after committing but before saving the result loses those clicks: at-most-once.')},
        {'id': 'c07', 'q': 'One ad gets a huge share of clicks. How do you stop it overloading one aggregator?',
         'a': 'Split the hot ad\'s events across several aggregators (add a sub-key), count in parallel, then merge the partial counts.'},
    ],
    'design': {
        'prompt': 'Design a system that aggregates ad clicks per ad per minute for billing and dashboards.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What queries, how fresh, how correct?',
             'bullets': ['Clicks per ad in the last M minutes; top 100 ads per minute; filters by country and device.', 'Results within minutes; correct for billing.',
                         f'≈ {avg_qps:,.0f} events/s average, ≈ {peak_qps:,.0f}/s peak.']},
            {'title': 'Data model', 'prompt': 'What is stored?',
             'bullets': ['Raw: (ad_id, click_time, user_id, ip, country).', 'Aggregated: (ad_id, minute, count, filter_id); top N per minute.']},
            {'title': 'High-level design', 'prompt': 'Sketch the flow.',
             'bullets': ['Kafka → stream aggregation → Kafka → aggregated DB → query service; raw DB on the side.'], 'diagram': 'pipeline'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Event time, watermarks, late events.', 'Exactly-once and dedupe.', 'Hot ads.', 'Reconciliation; Lambda vs Kappa.'], 'diagram': 'windows'},
        ],
    },
    'diagrams': [d_pipe, d_window],
}

write_catalog()
save_chapter(chapter)
