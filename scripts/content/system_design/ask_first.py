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
