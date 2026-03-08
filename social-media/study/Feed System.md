Pull model (compute feed on request)

Push model (fanout on write)

Hybrid

### default without any extra index other than the primary indexes
Gather  (cost=1000.43..9473.35 rows=9899 width=117) (actual time=1.055..38.371 rows=9200 loops=1)
  Workers Planned: 2
  Workers Launched: 2
  ->  Nested Loop  (cost=0.43..7483.45 rows=4125 width=117) (actual time=0.295..30.113 rows=3067 loops=3)
        ->  Parallel Seq Scan on posts  (cost=0.00..4498.33 rows=83333 width=117) (actual time=0.006..6.080 rows=66667 loops=3)
        ->  Memoize  (cost=0.43..0.46 rows=1 width=4) (actual time=0.000..0.000 rows=0 loops=200000)
              Cache Key: posts.user_id
              Cache Mode: logical
              Hits: 73984  Misses: 1792  Evictions: 0  Overflows: 0  Memory Usage: 123kB
              Worker 0:  Hits: 57948  Misses: 1633  Evictions: 0  Overflows: 0  Memory Usage: 112kB
              Worker 1:  Hits: 62913  Misses: 1730  Evictions: 0  Overflows: 0  Memory Usage: 118kB
              ->  Index Only Scan using followers_pkey on followers  (cost=0.42..0.45 rows=1 width=4) (actual time=0.002..0.002 rows=0 loops=5155)
                    Index Cond: ((followee_id = posts.user_id) AND (follower_id = 1))
                    Heap Fetches: 0
Planning Time: 0.231 ms
Execution Time: 38.672 ms


### after creating index on user_id on post
Nested Loop  (cost=0.29..4775.06 rows=9899 width=117)
  ->  Seq Scan on followers  (cost=0.00..3385.00 rows=99 width=4)
        Filter: (follower_id = 1)
  ->  Index Scan using idx_posts_user_id on posts  (cost=0.29..13.04 rows=100 width=117)
        Index Cond: (user_id = followers.followee_id)


### after creating index on folower_id
Nested Loop  (cost=5.37..1680.37 rows=9899 width=117) (actual time=0.093..5.284 rows=9200 loops=1)
  ->  Bitmap Heap Scan on followers  (cost=5.06..290.39 rows=99 width=4) (actual time=0.070..0.182 rows=92 loops=1)
        Recheck Cond: (follower_id = 1)
        Heap Blocks: exact=91
        ->  Bitmap Index Scan on idx_followers_follower_id  (cost=0.00..5.04 rows=99 width=0) (actual time=0.058..0.058 rows=92 loops=1)
              Index Cond: (follower_id = 1)
  ->  Memoize  (cost=0.30..13.05 rows=100 width=117) (actual time=0.008..0.045 rows=100 loops=92)
        Cache Key: followers.followee_id
        Cache Mode: logical
        Hits: 0  Misses: 92  Evictions: 0  Overflows: 0  Memory Usage: 1381kB
        ->  Index Scan using idx_posts_user_id on posts  (cost=0.29..13.04 rows=100 width=117) (actual time=0.008..0.025 rows=100 loops=92)
              Index Cond: (user_id = followers.followee_id)
Planning Time: 0.183 ms
Execution Time: 5.674 ms
