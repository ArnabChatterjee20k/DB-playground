Having an index that matches the columns in your ORDER BY clause can have a huge impact on performance, especially when used with LIMIT.
Example for the query

```
explain analyze SELECT *
FROM posts
WHERE user_id IN (
    SELECT followee_id
    FROM followers
    WHERE follower_id = 1
)
AND (posts.created_at, posts.id) < ('2026-03-09 12:00:00', 1530)
ORDER BY posts.created_at DESC, posts.id DESC
LIMIT 10;
```
having an index on (user_id, created_at DESC, id DESC) makes more sense if we see the filtering and whole thing
But postgres will not choose it as it might take more time as in the index table -> the sorting order is totally different

But if we are having an index on (posts.created_at DESC, posts.id DESC)
then it will directly get used as things are already being sorted in the index table according to the order
but a sort will be done though by the planner to sort all the fetch posts

For this query
```
query = sql.SQL("""
        SELECT *
        FROM posts
        WHERE user_id IN (
            SELECT followee_id
            FROM followers
            WHERE follower_id = %s
        )
        ORDER BY posts.created_at DESC
        LIMIT 10
    """)
```
Having index on the created_at will be directly used