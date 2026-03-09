from db import get_client
from psycopg2 import sql

def get_feed(user_id):
    """
    feed = all the user's following posts
    """
    client = get_client()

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
    with client.cursor() as cursor:
        cursor.execute(query, (user_id,))
        return cursor.fetchall()

def get_posts(user_id):
    client = get_client()
    query = sql.SQL("""
        select * from posts where user_id = %s
        order by posts.created_at desc limit 10
    """)
    with client.cursor() as cursor:
        cursor.execute(query, (user_id,))
        return cursor.fetchall()

def get_followers(user_id):
    client = get_client()
    query = sql.SQL("""
        select users.* from users
        join followers
        on users.id = followers.follower_id
        where followers.followee_id = %s limit 10
    """)
    with client.cursor() as cursor:
        cursor.execute(query, (user_id,))
        return cursor.fetchall()

def get_following(user_id):
    client = get_client()
    query = sql.SQL("""
        select users.* from users
        join followers
        on users.id = followers.followee_id
        where followers.follower_id = 3 limit 10
    """)
    with client.cursor() as cursor:
        cursor.execute(query, (user_id,))
        return cursor.fetchall()

def get_likes(post_id):
    pass

def get_comments():
    pass

def delete_user():
    pass

def like_post():
    # concurrently do this
    pass

def add_comment_to_a_post():
    # concurrently do this
    pass