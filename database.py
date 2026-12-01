import sqlite3

DB_NAME = "grocery_store.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS products
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       name
                       TEXT
                       NOT
                       NULL,
                       category
                       TEXT
                       NOT
                       NULL,
                       price
                       REAL
                       NOT
                       NULL,
                       stock_qty
                       INTEGER
                       NOT
                       NULL,
                       min_threshold
                       INTEGER
                       DEFAULT
                       5
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS sales
                   (
                       invoice_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       customer_name
                       TEXT
                       DEFAULT
                       'Walk-in',
                       customer_phone
                       TEXT,
                       subtotal
                       REAL
                       NOT
                       NULL,
                       tax
                       REAL
                       NOT
                       NULL,
                       grand_total
                       REAL
                       NOT
                       NULL,
                       sale_date
                       TIMESTAMP
                       DEFAULT
                       CURRENT_TIMESTAMP
                   )
                   """)

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS sale_items
                   (
                       item_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       invoice_id
                       INTEGER,
                       product_name
                       TEXT
                       NOT
                       NULL,
                       quantity
                       INTEGER
                       NOT
                       NULL,
                       price
                       REAL
                       NOT
                       NULL,
                       total
                       REAL
                       NOT
                       NULL,
                       FOREIGN
                       KEY
                   (
                       invoice_id
                   ) REFERENCES sales
                   (
                       invoice_id
                   )
                       )
                   """)

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_items = [
            ("Amul Taza Milk 1L", "Dairy", 54.0, 30, 5),
            ("Amul Butter 500g", "Dairy", 275.0, 18, 5),
            ("Aashirvaad Atta 5kg", "Staples", 240.0, 15, 5),
            ("Tata Salt 1kg", "Staples", 28.0, 4, 5),
            ("Fortune Sunflower Oil 1L", "Staples", 145.0, 20, 5),
            ("Maggi 4-Pack Noodles", "Snacks", 56.0, 40, 5),
            ("Good Day Butter Biscuits", "Snacks", 30.0, 50, 5),
            ("Coca Cola 750ml", "Beverages", 45.0, 3, 5),
            ("Real Mixed Fruit Juice 1L", "Beverages", 110.0, 12, 5),
            ("Dettol Original Soap 75g", "Personal Care", 40.0, 25, 5)
        ]
        cursor.executemany("""
                           INSERT INTO products (name, category, price, stock_qty, min_threshold)
                           VALUES (?, ?, ?, ?, ?)
                           """, sample_items)
        conn.commit()

    conn.commit()
    conn.close()


def add_product(name, category, price, stock_qty):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
                   INSERT INTO products (name, category, price, stock_qty)
                   VALUES (?, ?, ?, ?)
                   """, (name, category, float(price), int(stock_qty)))
    conn.commit()
    conn.close()


def fetch_all_products(search="", category="All"):
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")
    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_product(prod_id, name, category, price, stock_qty):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
                   UPDATE products
                   SET name      = ?,
                       category  = ?,
                       price     = ?,
                       stock_qty = ?
                   WHERE id = ?
                   """, (name, category, float(price), int(stock_qty), int(prod_id)))
    conn.commit()
    conn.close()


def delete_product(prod_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (int(prod_id),))
    conn.commit()
    conn.close()


def process_checkout(customer_name, customer_phone, cart_items, subtotal, tax, grand_total):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
                       INSERT INTO sales (customer_name, customer_phone, subtotal, tax, grand_total)
                       VALUES (?, ?, ?, ?, ?)
                       """, (customer_name or "Walk-in", customer_phone or "N/A", float(subtotal), float(tax),
                             float(grand_total)))
        invoice_id = cursor.lastrowid

        for item in cart_items:
            prod_id, prod_name, qty, unit_price, line_total = item

            cursor.execute("""
                           INSERT INTO sale_items (invoice_id, product_name, quantity, price, total)
                           VALUES (?, ?, ?, ?, ?)
                           """, (invoice_id, prod_name, int(qty), float(unit_price), float(line_total)))

            cursor.execute("""
                           UPDATE products
                           SET stock_qty = stock_qty - ?
                           WHERE id = ?
                           """, (int(qty), int(prod_id)))

        conn.commit()
        return invoice_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()