"""Chapter 20: Design a Metrics Monitoring and Alerting System (design chapter). Volume 2."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
SERVERS = 1_000 * 100      # 1,000 server pools × 100 machines
METRICS = 100
EVERY_S = 10
series = SERVERS * METRICS
points_s = series / EVERY_S
POINT_B = 16
raw_tb_year = points_s * POINT_B * 86_400 * 365 / 1e12

# downsampling example: 10-second CPU samples → 1-minute averages
RAW = [62, 64, 61, 90, 88, 63]          # one minute of 10 s samples
avg = sum(RAW) / len(RAW)

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: collection to alert
N1 = [node('agent', 'Agents on servers', L, 40, w=136), node('kafka', 'Kafka', R, 40),
      node('cons', 'Consumers', R, 150), node('tsdb', 'Time-series DB', L, 150, 'db', w=124),
      node('alert', 'Alert manager', L, 260, w=124), node('pager', 'PagerDuty / email', R, 260, 'client', w=136)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'agent', 'kafka'), H(2, 'cons', 'kafka'), H(3, 'cons', 'tsdb'), H(4, 'alert', 'tsdb'), H(5, 'alert', 'pager')],
          'from a CPU sample to a page',
          'Every server reports ~100 metrics every 10 seconds. A burst of high CPU should page the on-call engineer once, not 500 times.',
          ['An agent on each server pushes samples like cpu.load{host=web-17, region=ap-south-1} = 0.91 to Kafka (or a collector scrapes them: pull).',
           'Consumers read from Kafka. Kafka buffers spikes and lets the database go down for a while without losing data.',
           'They write the points into a time-series database (InfluxDB, Prometheus, or similar), which stores each series compressed in time order.',
           'The alert manager evaluates rules every minute, such as "avg CPU over 5 minutes > 0.9", by querying the database.',
           'A rule fires. Alerts are deduplicated and grouped (500 hosts → one incident), then sent to PagerDuty, email or Slack, with retries.'],
          extras={1: ([text('sample', 'cpu.load{host=web-17,region=ap-south-1} 0.91 @ 10:00:10')], {}),
                  4: ([mp('rule', [('expr', 'avg_over_time(cpu.load[5m]) > 0.9'), ('for', '2m'), ('severity', 'page')])], {})})
d_pipeline = diagram('pipeline', 'From sample to alert', 'cpu.load on web-17', S1)

# ---------------------------------------------------------------- diagram 2: storage tricks
S2 = Steps()
S2.add('A time series is one metric with one set of labels: a list of (timestamp, value), always appended at the end.',
       arr([str(v) for v in RAW], label='cpu % on web-17, one point every 10 s'))
S2.add('Delta encoding: timestamps are 10 s apart, so store the first one and then tiny differences. Values that barely change compress the same way.',
       arr(['10:00:00', '+10', '+10', '+10', '+10', '+10'], label='timestamps stored', indices=False))
S2.add(f'Downsampling: after a week, keep 1-minute averages instead of 10-second points ({len(RAW)}× less). After a month, 1-hour averages.',
       arr([str(v) for v in RAW], {3: 'compare', 4: 'compare'}, label='raw (10 s)'), text('1-minute average', f'{avg:.1f}'))
S2.add('Retention by age: hot recent data on fast disks, older rolled-up data on cheap storage, delete what nobody queries.',
       mp('retention', [('0–7 days', 'raw, 10 s'), ('7–30 days', '1 min'), ('30 days–1 year', '1 hour')]))
d_storage = diagram('storage', 'Storing time series', 'one minute of CPU', S2)

chapter = {
    'slug': 'metrics-monitoring', 'title': 'Design a Metrics Monitoring and Alerting System', 'kind': 'design',
    'blurb': 'Collect millions of metric series, store them in a time-series database, query dashboards, and page someone when a rule fires.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Collect operational metrics (CPU, latency, error rate) from every server, keep them for a year, draw dashboards, and alert the on-call engineer when a rule breaks. Logs and traces are out of scope.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{SERVERS:,} machines × {METRICS} metrics = {series / 1e6:.0f}M time series.',
                     f'One point every {EVERY_S} s ≈ {points_s / 1e6:.0f}M points/s to write.',
                     f'At ~{POINT_B} bytes a point, a year of raw data is ≈ {raw_tb_year:,.0f} TB: hence compression and downsampling.']},
        {'heading': 'The core design',
         'bullets': ['Collection: agents push, or collectors pull (scrape) from service endpoints found by service discovery.',
                     'Kafka between collection and storage absorbs spikes; consumers write into a time-series database.',
                     'A query service (with a cache) feeds dashboards (Grafana) and the alert manager.']},
        {'heading': 'Key decisions',
         'bullets': ['Pull vs push: pull makes it easy to tell a dead server from a quiet one; push works for short-lived jobs and behind firewalls.',
                     'Use a real time-series database: write-heavy appends, compression, queries by label and time range.',
                     'Downsample and expire old data.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Alert fatigue: group, dedupe and silence alerts.', 'Watch the monitoring system itself from outside.',
                     'Label cardinality: a label like user_id creates millions of series and can sink the database.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Metrics monitoring: walk through how a CPU sample becomes a page.',
         'a': 'Agent or scraper collects it → Kafka → consumers write it to a time-series DB → the alert manager evaluates rules on a schedule → a rule fires → dedupe and group → PagerDuty, email or Slack.', 'diagram': 'pipeline'},
        {'id': 'c02', 'q': 'Pull vs push for collecting metrics?',
         'a': 'Pull: collectors scrape known endpoints; a failed scrape tells you the server is down. Push: agents send to collectors; suits short-lived jobs and hosts behind firewalls. Both work at scale.'},
        {'id': 'c03', 'q': 'Why put Kafka between collectors and the database?',
         'a': 'It buffers spikes and outages: if the database slows or goes down, data waits in Kafka instead of being lost.',
         'followUp': ('What does Kafka add to run?', 'Another system to operate. Some designs skip it and rely on the database\'s own write path.')},
        {'id': 'c04', 'q': 'Why not store metrics in a normal relational database?',
         'a': 'The load is constant heavy appends and range queries by label and time. Time-series databases compress series in time order and index by labels, doing this far better.'},
        {'id': 'c05', 'q': 'How do time-series databases keep storage small?',
         'a': 'Delta (and delta-of-delta) encoding for timestamps and values, downsampling old data to coarser averages, and deleting data past retention.', 'diagram': 'storage'},
        {'id': 'c06', 'q': 'What is label cardinality, and why does it matter?',
         'a': 'The number of distinct label combinations. Each is its own series, so a label like user_id or request_id can explode the series count and overload the database.'},
        {'id': 'c07', 'q': 'How do you avoid paging someone 500 times for one problem?',
         'a': 'The alert manager deduplicates (same alert, same incident), groups related alerts, and supports silences and inhibition (a node-down alert hides its CPU alerts).'},
    ],
    'design': {
        'prompt': 'Design a metrics monitoring and alerting system for a large company\'s servers.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What is collected and kept?',
             'bullets': ['Operational metrics; dashboards; alerts by email, phone, Slack; keep a year with lower resolution over time.',
                         f'{series / 1e6:.0f}M series, ≈ {points_s / 1e6:.0f}M points/s.']},
            {'title': 'Data model', 'prompt': 'What is a metric?',
             'bullets': ['name + labels (host, region) + (timestamp, value) points.', 'A series = one name with one label set.']},
            {'title': 'High-level design', 'prompt': 'Which components?',
             'bullets': ['Collection (pull or push) → Kafka → consumers → time-series DB.', 'Query service + cache → dashboards; alert manager → notification channels.'],
             'diagram': 'pipeline'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Pull vs push.', 'Compression, downsampling, retention.', 'Alert dedupe and grouping.', 'Cardinality limits.'], 'diagram': 'storage'},
        ],
    },
    'diagrams': [d_pipeline, d_storage],
}

write_catalog()
save_chapter(chapter)
