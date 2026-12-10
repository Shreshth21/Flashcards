"""Chapter 25: Design a Real-time Gaming Leaderboard (design chapter). Volume 2."""
import bisect
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 5_000_000
MAU = 25_000_000
GAMES = 10
PEAK = 5
score_qps = DAU * GAMES / 86_400
peak_qps = score_qps * PEAK
ENTRY_B = 26 * 2          # user id + score, with sorted-set overhead roughly doubling it
mem_mb = MAU * ENTRY_B / 1e6

# a real sorted set, simulated
board = {'ana': 870, 'ben': 940, 'che': 610, 'dev': 990, 'eli': 720}


def ranked():
    return sorted(board.items(), key=lambda kv: -kv[1])


before = ranked()
board['che'] += 350      # che wins a match: ZINCRBY
after = ranked()
che_rank = [u for u, _ in after].index('che') + 1

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: a win updates the board
N1 = [node('client', 'Player', L, 40, 'client'), node('game', 'Game service', R, 40),
      node('lb', 'Leaderboard service', R, 150, w=136), node('db', 'MySQL (history)', L, 150, 'db', w=124),
      node('redis', 'Redis sorted set', R, 260, 'cache', w=136)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'client', 'game'), H(2, 'game', 'lb'), H(3, 'lb', 'redis'), H(4, 'lb', 'db')],
          'a win updates the board',
          'Che wins a match worth 350 points. The leaderboard for this month is one Redis sorted set: members are users, scores are points.',
          ['The client tells the game service the match result.',
           'The game service (never the client, which could cheat) calls the leaderboard service.',
           'ZINCRBY leaderboard:2026-12 350 che: O(log n), and the set stays sorted.',
           'The score event is also written to MySQL, so the board can be rebuilt if Redis is lost.'],
          extras={3: ([mp('leaderboard:2026-12 (after)', [(u, s) for u, s in after], {'che': 'good'})], {})})
d_update = diagram('update', 'Updating a score', 'che +350', S1)

# ---------------------------------------------------------------- diagram 2: sorted set operations
S2 = Steps()
S2.add('A sorted set keeps members ordered by score (a skip list plus a hash map), so rank queries are O(log n).',
       arr([f'{u} {s}' for u, s in before], label='before (highest first)', indices=False))
S2.add('ZINCRBY adds to a member\'s score and moves it to its new place.',
       arr([f'{u} {s}' for u, s in after], {[u for u, _ in after].index('che'): 'good'}, label='after che +350', indices=False))
S2.add('Top 10: ZREVRANGE leaderboard 0 9 WITHSCORES.', arr([f'{u} {s}' for u, s in after[:3]], label='top 3', indices=False))
S2.add(f'A player\'s rank: ZREVRANK leaderboard che → {che_rank - 1} (0-based), so che is #{che_rank}. Players around them: ZREVRANGE with rank ± 4.',
       text('che', f'rank #{che_rank}, score {board["che"]}'))
d_zset = diagram('sorted-set', 'Sorted set operations', 'monthly leaderboard', S2)

chapter = {
    'slug': 'leaderboard', 'title': 'Design a Real-time Gaming Leaderboard', 'kind': 'design',
    'blurb': 'Top 10 and "my rank" in real time: a Redis sorted set per month, scores written by the server, MySQL for history.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Players earn points by winning matches. Show the top 10 for the month and each player\'s own rank (and the players around them), updated in real time.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU / 1e6:.0f}M daily players × {GAMES} games ≈ {score_qps:,.0f} score updates/s, ≈ {peak_qps:,.0f}/s at peak.',
                     f'{MAU / 1e6:.0f}M monthly players × ~{ENTRY_B} bytes ≈ {mem_mb:,.0f} MB: one Redis server holds it easily.']},
        {'heading': 'The core design',
         'bullets': ['A Redis sorted set per month: ZINCRBY on a win, ZREVRANGE for the top 10, ZREVRANK for a player\'s rank.',
                     'The game service updates scores server-side; clients never send their own score.',
                     'MySQL keeps score history and user profiles; Redis can be rebuilt from it.']},
        {'heading': 'Key decisions',
         'bullets': ['Why not SQL: ORDER BY score over millions of rows for every rank lookup is too slow; the sorted set does it in O(log n).',
                     'Ties: break by who reached the score first (encode time into the score).']},
        {'heading': 'Beyond the basics',
         'bullets': ['Too big for one Redis: shard by score range (fixed partitions, rank = local rank + players in higher shards) or by user hash (scatter-gather for the top 10).',
                     'Cache top-10 player profiles.', 'Replicas for read load and failover.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Leaderboard: why not compute ranks with SQL ORDER BY score?',
         'a': 'Every rank lookup would sort or scan millions of rows, which is too slow to do continuously. A sorted set keeps the order as scores change, with O(log n) updates and rank queries.', 'diagram': 'sorted-set'},
        {'id': 'c02', 'q': 'Which Redis commands run the leaderboard?',
         'a': 'ZINCRBY to add points; ZREVRANGE 0 9 WITHSCORES for the top 10; ZREVRANK for a player\'s rank; ZREVRANGE around that rank for the neighbours. (Since Redis 6.2, ZRANGE … REV is the preferred spelling of ZREVRANGE.)', 'diagram': 'sorted-set'},
        {'id': 'c03', 'q': 'Who updates a player\'s score, and why?',
         'a': 'The game service on the server, after the match result is verified. If clients sent scores, players could cheat.', 'diagram': 'update'},
        {'id': 'c04', 'q': 'How do you handle a new month?',
         'a': 'Use a key per month (leaderboard:2026-12). A new month starts writing to a new key; old ones are kept for history or expired.'},
        {'id': 'c05', 'q': 'How do you break ties?',
         'a': 'Whoever reached the score first ranks higher: store score and time together (e.g. score × 10^k plus a value that shrinks over time) or keep a timestamp alongside.'},
        {'id': 'c06', 'q': 'The leaderboard outgrows one Redis. How do you shard it?',
         'a': 'By score range: each shard holds a band of scores; a rank is the local rank plus the counts in higher shards, and the top 10 is in one shard. Or by user hash: easy writes, but the top 10 needs scatter-gather across shards.'},
        {'id': 'c07', 'q': 'What if Redis loses the data?',
         'a': 'Rebuild the sorted set by replaying score events from MySQL. Redis replicas with failover avoid most rebuilds.'},
    ],
    'design': {
        'prompt': 'Design a real-time leaderboard for a mobile game.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What is shown?',
             'bullets': ['Top 10; a player\'s rank and neighbours; monthly reset; real-time updates.', f'≈ {peak_qps:,.0f} updates/s at peak; {MAU / 1e6:.0f}M players.']},
            {'title': 'API and data', 'prompt': 'Which calls?',
             'bullets': ['POST /scores (from the game service); GET /leaderboard/top10; GET /leaderboard/{user}.', 'Redis sorted set per month; MySQL for history.']},
            {'title': 'High-level design', 'prompt': 'Sketch it.', 'bullets': ['Client → game service → leaderboard service → Redis; history to MySQL.'], 'diagram': 'update'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['SQL vs sorted set.', 'Ties.', 'Sharding by score range vs hash.', 'Rebuilding after failure.'], 'diagram': 'sorted-set'},
        ],
    },
    'diagrams': [d_update, d_zset],
}

write_catalog()
save_chapter(chapter)
