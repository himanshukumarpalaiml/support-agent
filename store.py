import sqlite3
import os
def db():
    c = sqlite3.connect(os.environ.get("SHOP_DB", "shop.db"))
    c.row_factory = sqlite3.Row
    return c

def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, owner TEXT, item TEXT, price REAL, days INTEGER, final_sale INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS refunds(order_id TEXT PRIMARY KEY, status TEXT)")
        c.executemany("INSERT OR IGNORE INTO orders VALUES(?,?,?,?,?,?)", [
            ("A101", "himanshu", "backpack", 80, 20, 0),
            ("A102", "himanshu", "engraved bottle", 25, 5, 1),
            ("B200", "other", "tent", 120, 10, 0)])
            