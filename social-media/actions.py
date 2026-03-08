from db import get_client
def get_feed(user_id):
    """
        feed = all the user's following post with pagination
    """
    client = get_client()
    with client.cursor() as cursor:
        query = """
                    select * from posts where user_id in(
                        select followee_id from followers where followee_id = user_id;
                    )
                """

def get_posts():
    pass

def get_followers():
    pass

def get_following():
    pass

def get_likes():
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