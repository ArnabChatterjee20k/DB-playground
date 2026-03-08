from db import get_client

def init_schema():
    client = get_client()
    with client.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id serial PRIMARY KEY,
                name TEXT NOT NULL,
                followers INTEGER default 0,
                following INTEGER default 0,
                posts INTEGER default 0
            )
        """)

        # a many to many relationship between user and user
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS followers(
                followee_id INTEGER NOT NULL,
                follower_id INTEGER NOT NULL,
                PRIMARY KEY (followee_id, follower_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts(
                id serial PRIMARY KEY,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                likes INTEGER default 0,
                comments INTEGER default 0,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments(
                id serial PRIMARY KEY,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                path TEXT NOT NULL,
                parent_id INTEGER,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # a many to many relationship between user and posts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS likes(
                id serial PRIMARY KEY,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL
            )
        """)
        client.commit()
        with client.cursor() as cursor:
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public';
            """)
            
            tables = cursor.fetchall()
            print(tables)
    
def init_indexes():
    client = get_client()

    with client.cursor() as cursor:
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_user_created
            ON posts (user_id, created_at DESC);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_created
            ON posts (created_at DESC);
        """)

    # postgres support transactional ddl
    client.commit()
    print("Indexes created successfully.")

import random
from faker import Faker
def seed_database():
    fake = Faker()

    NUM_USERS = 2000
    # each user should have 100 posts
    POSTS_PER_USER = 100
    # each post should have this many likes and comments (uniform distribution)
    LIKES_PER_POST = 10
    COMMENTS_PER_POST = 10
    # each user should follow 100 other users
    FOLLOWERS_PER_USER = 100
    BATCH_SIZE = 5000

    client = get_client()

    with client.cursor() as cursor:

        # ---------------- USERS ----------------
        print("Seeding users...")

        users_batch = [(fake.name(),) for _ in range(NUM_USERS)]

        cursor.executemany(
            "INSERT INTO users (name) VALUES (%s)",
            users_batch
        )
        client.commit()

        cursor.execute("SELECT id FROM users")
        user_ids = [row[0] for row in cursor.fetchall()]

        # ---------------- POSTS ----------------
        print("Seeding posts...")

        posts_batch = []

        for user_id in user_ids:
            for _ in range(POSTS_PER_USER):
                posts_batch.append((
                    user_id,
                    fake.paragraph(nb_sentences=3),
                ))

                if len(posts_batch) >= BATCH_SIZE:
                    cursor.executemany(
                        "INSERT INTO posts (user_id, content) VALUES (%s, %s)",
                        posts_batch
                    )
                    posts_batch.clear()

        if posts_batch:
            cursor.executemany(
                "INSERT INTO posts (user_id, content) VALUES (%s, %s)",
                posts_batch
            )

        client.commit()

        cursor.execute("SELECT id FROM posts")
        post_ids = [row[0] for row in cursor.fetchall()]

        # ---------------- LIKES ----------------
        print("Seeding likes...")

        likes_batch = []

        for post_id in post_ids:
            # give each post the same number of likes
            # choose distinct users for more realistic data
            liked_users = random.sample(user_ids, LIKES_PER_POST)
            for user_id in liked_users:
                likes_batch.append((post_id, user_id))

                if len(likes_batch) >= BATCH_SIZE:
                    cursor.executemany(
                        """
                        INSERT INTO likes (post_id, user_id)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                        """,
                        likes_batch
                    )
                    likes_batch.clear()

        if likes_batch:
            cursor.executemany(
                """
                INSERT INTO likes (post_id, user_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
                """,
                likes_batch
            )

        client.commit()

        # ---------------- COMMENTS ----------------
        print("Seeding comments...")

        comments_batch = []

        for post_id in post_ids:
            for _ in range(COMMENTS_PER_POST):
                comments_batch.append((
                    post_id,
                    random.choice(user_ids),
                    fake.sentence(),
                    None
                ))

                if len(comments_batch) >= BATCH_SIZE:
                    cursor.executemany(
                        """
                        INSERT INTO comments (post_id, user_id, path, parent_id)
                        VALUES (%s, %s, %s, %s)
                        """,
                        comments_batch
                    )
                    comments_batch.clear()

        if comments_batch:
            cursor.executemany(
                """
                INSERT INTO comments (post_id, user_id, path, parent_id)
                VALUES (%s, %s, %s, %s)
                """,
                comments_batch
            )

        client.commit()

        # ---------------- FOLLOWERS ----------------
        print("Seeding followers...")

        followers_batch = []

        for followee in user_ids:
            # choose 50 random distinct followers (excluding self)
            selected_followers = random.sample(
                [u for u in user_ids if u != followee],
                FOLLOWERS_PER_USER
            )

            for follower in selected_followers:
                followers_batch.append((followee, follower))

                if len(followers_batch) >= BATCH_SIZE:
                    cursor.executemany(
                        """
                        INSERT INTO followers (followee_id, follower_id)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                        """,
                        followers_batch
                    )
                    followers_batch.clear()

        if followers_batch:
            cursor.executemany(
                """
                INSERT INTO followers (followee_id, follower_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
                """,
                followers_batch
            )

        client.commit()

    print("Seeding complete 🚀")


# init_schema()
init_indexes()
# seed_database()