import psycopg2 as pg

def get_client():
    connection = pg.connect('postgresql://user:password@localhost:5432/social')
    return connection

def get_queue():
    # a normal queue
    pass