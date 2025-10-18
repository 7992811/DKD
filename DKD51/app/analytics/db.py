import sqlite3, os
DB_PATH = os.path.join(os.getcwd(), "dkd.db")
def init_db():
    conn = sqlite3.connect(DB_PATH); cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, hash TEXT UNIQUE, title TEXT, url TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);""")
    cur.execute("""CREATE TABLE IF NOT EXISTS clicks(id INTEGER PRIMARY KEY AUTOINCREMENT, post_hash TEXT, action TEXT, user_id INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);""")
    conn.commit(); conn.close()
def insert_post(h,t,u):
    conn=sqlite3.connect(DB_PATH); cur=conn.cursor(); cur.execute("INSERT OR IGNORE INTO posts(hash,title,url) VALUES(?,?,?)",(h,t,u)); conn.commit(); conn.close()
def post_exists(h)->bool:
    conn=sqlite3.connect(DB_PATH); cur=conn.cursor(); cur.execute("SELECT 1 FROM posts WHERE hash=? LIMIT 1",(h,)); row=cur.fetchone(); conn.close(); return row is not None
def add_click(h,a,uid):
    conn=sqlite3.connect(DB_PATH); cur=conn.cursor(); cur.execute("INSERT INTO clicks(post_hash,action,user_id) VALUES(?,?,?)",(h,a,uid)); conn.commit(); conn.close()
def ctr_stats(h):
    conn=sqlite3.connect(DB_PATH); cur=conn.cursor(); cur.execute("SELECT action, COUNT(*) FROM clicks WHERE post_hash=? GROUP BY action",(h,)); d=dict(cur.fetchall()); conn.close(); return {"more":d.get("more",0),"like":d.get("like",0),"dislike":d.get("dislike",0)}
