"""
"Ask first" questions for each HLD design chapter: what to clarify before designing, and why each
answer changes the design. sdlib.save_chapter adds them to a chapter's JSON; running this file
adds them to the chapter files already built:  python3 scripts/content/system_design/ask_first.py
"""
import json
import os

ASK = {
    'rate-limiter': [
        ('Client-side or server-side, and does it sit in an API gateway?', 'Decides where the limiter lives: in each service, or as middleware every request passes through.'),
        ('Limit by what: user ID, IP address, API key?', 'Sets the counter key, and how many counters you store.'),
        ('How many requests per second across the system?', 'Tells you whether one Redis is enough or counters must be spread out.'),
        ('One server or many, behind a load balancer?', 'Many servers need a shared counter store, or limits leak.'),
        ('Should throttled users be told, and how?', 'Adds the 429 response and the X-Ratelimit headers.'),
    ],
    'key-value-store': [
        ('How big are values, and how many keys?', 'Small values mean one table; billions of keys mean partitioning across many nodes.'),
        ('Do we need strong consistency, or is eventual fine?', 'The main trade-off: quorums and conflict handling depend on it.'),
        ('Must writes keep working during a network split?', 'CAP: choosing availability means accepting stale reads and fixing conflicts later.'),
        ('What latency is acceptable for reads and writes?', 'Decides how many replicas a request waits for (R and W).'),
        ('Will nodes be added and removed often?', 'Calls for consistent hashing so only a slice of keys moves.'),
    ],
    'unique-id-generator': [
        ('Must IDs be numbers only, and how many bits?', 'Rules out UUIDs (128 bits, letters) if they must fit in 64 bits.'),
        ('Do IDs need to sort by time?', 'Leads to a timestamp prefix, as in Twitter Snowflake.'),
        ('How many IDs per second?', 'Sets the sequence bits per millisecond (12 bits = 4,096 per ms per machine).'),
        ('How many machines generate IDs?', 'Sets the machine-ID bits, and whether they need coordination.'),
    ],
    'url-shortener': [
        ('How many new URLs a day, and how many redirects?', 'Sets storage and cache size; redirects outnumber writes about 10 to 1.'),
        ('How short must the short URL be?', 'Decides the code length: 7 base-62 characters give about 3.5 trillion codes.'),
        ('Can a short URL be edited or deleted?', 'If not, redirects can be cached forever.'),
        ('Do we need click counts?', 'Picks the redirect: 302 sends every click through us so we can count it; 301 lets browsers cache it.'),
        ('Can users choose a custom alias?', 'Adds a uniqueness check on every write.'),
    ],
    'web-crawler': [
        ('What is it for: search indexing, archiving, data mining?', 'Decides what to store and how fresh pages must be.'),
        ('How many pages a month?', 'Sets the fetch rate and the storage, often petabytes.'),
        ('HTML only, or images and PDFs too?', 'Changes parsers and storage size.'),
        ('Should it re-crawl pages that change?', 'Adds per-site freshness rules and priorities to the URL frontier.'),
        ('How long do we keep pages, and what about duplicates?', 'Adds content hashing to skip pages already seen.'),
    ],
    'notification-system': [
        ('Which channels: push, SMS, email?', 'Each needs its own third-party service and worker.'),
        ('Real-time, or is a short delay fine?', 'Lets you put a queue between services and senders.'),
        ('How many notifications a day?', 'Sizes the queues and the worker pool.'),
        ('Who triggers them: our services, scheduled jobs, or both?', 'Shapes the API and whether you need a scheduler.'),
        ('Can users opt out per channel?', 'Adds a settings check before every send.'),
    ],
    'news-feed': [
        ('Mobile, web, or both?', 'Affects the API and how much of the feed to send at once.'),
        ('How many friends can a user have?', 'Decides fan-out on write versus on read, especially for celebrities.'),
        ('Is the feed in time order or ranked?', 'Ranking adds a scoring service and more data per post.'),
        ('Can posts contain images and video?', 'Adds media storage and a CDN.'),
        ('How many daily users?', 'Sets the size of the feed cache.'),
    ],
    'chat-system': [
        ('One-on-one, group chat, or both? How big can a group be?', 'Group size decides how messages fan out to members.'),
        ('Mobile, web, or both?', 'Both means syncing across devices per user.'),
        ('How many daily users?', 'Sets how many open connections the chat servers hold.'),
        ('Do we need online status and read receipts?', 'Adds a presence service and heartbeats.'),
        ('How long is chat history kept? Is it encrypted end to end?', 'Shapes storage and whether servers can read messages.'),
    ],
    'search-autocomplete': [
        ('Only prefix matches, or anywhere in the query?', 'Prefix-only allows a trie.'),
        ('How many suggestions, and how are they ranked?', 'Top 5 by popularity means storing top-k at each trie node.'),
        ('How fast must suggestions appear?', 'Around 100 ms, so serve from memory and cache on the client.'),
        ('English only, or other languages too?', 'Changes how text is stored and matched.'),
        ('How fresh must popularity be: real-time or weekly?', 'Weekly allows rebuilding the trie offline in batches.'),
    ],
    'youtube': [
        ('What matters most: uploading or watching?', 'Watching dominates, so the CDN and streaming come first.'),
        ('Which devices and resolutions?', 'Sets the transcoding formats per video.'),
        ('How many daily users, and the biggest video size?', 'Sizes storage and upload handling.'),
        ('Do we need captions, comments and recommendations?', 'Agree what to skip so the core gets the time.'),
        ('Can we use a cloud CDN?', 'Usually yes, and it changes the cost discussion.'),
    ],
    'google-drive': [
        ('Which features: upload, download, sync, sharing, versions?', 'Each adds a service; agree what is in scope.'),
        ('Which file types, and the largest file size?', 'Big files need chunked, resumable uploads.'),
        ('How many users, and how much storage each?', 'Sizes block storage, often petabytes.'),
        ('Do we keep old versions?', 'Adds metadata per version and deduplicated blocks.'),
        ('Must files be encrypted at rest?', 'Adds key management to storage.'),
    ],
    # ---------------------------------------------------------------- Volume 2
    'proximity-service': [
        ('What search radius, and can users change it?', 'Sets the geohash precision (or quadtree depth) you search.'),
        ('How many businesses, and how many searches a day?', 'Shows it is read-heavy and that the index fits in memory, so no sharding.'),
        ('Must new or edited businesses appear in search at once?', 'If next day is fine, the index can be rebuilt in a nightly job.'),
        ('Any filters beyond distance (open now, price, rating)?', 'Filters run after the geo lookup, or need extra indexes.'),
        ('Is it global?', 'Leads to regional deployments near users, and data-residency rules.'),
    ],
    'nearby-friends': [
        ('What radius counts as nearby, and how often do locations refresh?', 'Sets the update rate, which drives everything else.'),
        ('How many friends can a user have?', 'Sets the fan-out per update, the real bottleneck.'),
        ('Do we need location history?', 'Adds a write-heavy history store off the hot path.'),
        ('What happens when a user goes inactive?', 'Leads to a TTL on the location cache so they vanish on their own.'),
        ('Only friends, or strangers nearby too?', 'Strangers need geohash-based channels instead of friend channels.'),
    ],
    'google-maps': [
        ('Which features: map display, directions, ETA, traffic, rerouting?', 'Each is a separate subsystem: tiles, routing, location and traffic.'),
        ('Driving only, or walking, cycling and transit too?', 'Different graphs and speed models per mode.'),
        ('How fresh must traffic and ETA be?', 'Decides how often phones send locations and how often ETAs are recomputed.'),
        ('Must the map work offline?', 'Means downloadable tile packs per region.'),
        ('How many users navigate at once?', 'Sets the location write rate, and argues for batching on the phone.'),
    ],
    'message-queue': [
        ('Is it a simple queue, or must messages be kept and replayed?', 'Replay and retention lead to a log on disk rather than delete-on-read.'),
        ('Must messages stay in order?', 'Order holds per partition, so related messages need the same key.'),
        ('Which delivery guarantee: at most once, at least once, exactly once?', 'Decides acks, offset commits and idempotency.'),
        ('How long are messages kept, and how much data per second?', 'Sizes the disks and the number of brokers.'),
        ('Can losing a broker lose acknowledged messages?', 'If not, replicate partitions and use acks=all.'),
    ],
    'metrics-monitoring': [
        ('How many servers and metrics, and how often are they collected?', 'Gives the number of series and points per second.'),
        ('How long is data kept, and at what resolution?', 'Leads to downsampling and tiered retention.'),
        ('Logs and traces too, or only metrics?', 'Agree the scope: logs and traces are separate systems.'),
        ('Which alert channels: email, phone, Slack, PagerDuty?', 'The alert manager needs a sender for each, with retries.'),
        ('Pull or push collection?', 'Depends on the network layout and short-lived jobs.'),
    ],
    'ad-click-aggregation': [
        ('Which numbers are needed: clicks per ad per minute, top N?', 'Defines the windows and the aggregated data model.'),
        ('How fresh must they be, and are they used for billing?', 'Billing means correctness matters more than latency: exactly-once and reconciliation.'),
        ('What about late or duplicate events?', 'Leads to event time, watermarks and dedupe by event ID.'),
        ('Which filters: country, device, IP?', 'Pre-aggregate on those dimensions.'),
        ('How many clicks a day, and what peak?', 'Sizes Kafka partitions and aggregation nodes.'),
    ],
    'hotel-reservation': [
        ('Does a guest book a room type or a specific room?', 'Booking by type means inventory per type and night, with rooms assigned at check-in.'),
        ('Is overbooking allowed, and by how much?', 'Changes the availability check (reserved < total × 1.1).'),
        ('Can a guest be charged or booked twice by a retry?', 'Needs an idempotency key on every reservation.'),
        ('How many hotels and rooms?', 'Shows it fits one database; shard by hotel only when traffic grows.'),
        ('Do prices change by date?', 'Adds a rate table per hotel, room type and date.'),
    ],
    'email-service': [
        ('Which features: send, receive, search, folders, spam filtering?', 'Each needs its own part of the pipeline.'),
        ('How many users, and how much mail per user per day?', 'Sizes storage (petabytes) and the SMTP pipelines.'),
        ('Do we need real-time updates in the web app?', 'Adds WebSocket servers alongside plain HTTPS.'),
        ('How big can attachments be?', 'Large attachments go to object storage, not the metadata store.'),
        ('Must old IMAP/POP clients work?', 'Adds protocol servers on top of the same storage.'),
    ],
    'object-storage': [
        ('Which features: buckets, versioning, large uploads, listing?', 'Versioning and multipart upload shape the metadata model.'),
        ('How durable must data be?', 'Eleven nines leads to replication or erasure coding across failure domains.'),
        ('What object sizes: many small, a few huge, or both?', 'Small objects get packed into large files; huge ones need multipart upload.'),
        ('How much data, and how fast does it grow?', 'Decides whether erasure coding\'s storage savings are worth its cost.'),
        ('Strong consistency for reads after writes?', 'Write data, then metadata, so a reader never sees a half-written object.'),
    ],
    'leaderboard': [
        ('Who updates scores: the client or the server?', 'The server, or players will cheat.'),
        ('Top 10 only, or every player\'s rank too?', 'Per-player rank is what makes SQL too slow and calls for a sorted set.'),
        ('How many players, and when does the board reset?', 'Shows it fits in one Redis; a key per month handles resets.'),
        ('How are ties broken?', 'Decides whether time is encoded into the score.'),
        ('Must it update in real time?', 'Rules out recomputing the board in a batch job.'),
    ],
    'payment-system': [
        ('Pay-in only, or pay-out to sellers too?', 'Pay-out adds a separate flow and provider.'),
        ('Do we store card numbers, or use a PSP\'s hosted page?', 'A hosted page keeps card data, and most compliance work, off our servers.'),
        ('How many transactions per second?', 'Usually modest: the design is about correctness, not throughput.'),
        ('What happens when a call to the PSP times out?', 'Leads to retries with an idempotency key, never double charges.'),
        ('How do we prove our books match the PSP\'s?', 'Leads to a double-entry ledger and nightly reconciliation.'),
    ],
    'digital-wallet': [
        ('How many transfers per second?', 'At a million, accounts span many shards, so transfers need distributed transactions.'),
        ('Must any past balance be reproducible for auditors?', 'Points to event sourcing.'),
        ('Can a balance ever go negative?', 'Every transfer must check and reserve funds first.'),
        ('Transfers within the wallet only, or to banks too?', 'External transfers add a payment flow with reconciliation.'),
        ('What latency is acceptable?', 'Decides between 2PC, TC/C and sagas.'),
    ],
    'stock-exchange': [
        ('Which order types: limit only, or market and stop too?', 'Each type changes the matching rules.'),
        ('How many symbols and orders per second?', 'Sizes the matching engines per symbol group.'),
        ('What latency is expected on the critical path?', 'Microseconds means one server, in memory, no network hops.'),
        ('Must every order be recoverable after a crash?', 'Leads to sequencing and an event store that can be replayed.'),
        ('Who gets market data, and how fairly?', 'Leads to multicast so all subscribers see it at once.'),
    ],
}


def as_json(slug):
    return [{'q': q, 'why': w} for q, w in ASK.get(slug, [])]


if __name__ == '__main__':
    root = os.path.join(os.path.dirname(__file__), '../../../content/system-design/chapters')
    for slug in ASK:
        path = os.path.join(root, f'{slug}.json')
        with open(path) as f:
            ch = json.load(f)
        ch['askFirst'] = as_json(slug)
        with open(path, 'w') as f:
            json.dump(ch, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print(slug, len(ch['askFirst']))
