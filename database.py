import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
import config


class Database:
    def __init__(self, db_path: str = config.DB_PATH):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                product_id TEXT,
                name TEXT,
                added_date TEXT DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        ''')

        # Price history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                price REAL,
                currency TEXT DEFAULT 'USD',
                in_stock INTEGER DEFAULT 1,
                checked_date TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')

        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                message TEXT,
                sent_date TEXT DEFAULT CURRENT_TIMESTAMP,
                notification_type TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')

        conn.commit()
        conn.close()

    def add_product(self, url: str, product_id: str = None, name: str = None) -> int:
        """Add a new product to track"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                'INSERT INTO products (url, product_id, name) VALUES (?, ?, ?)',
                (url, product_id, name)
            )
            conn.commit()
            product_db_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            # Product already exists
            cursor.execute('SELECT id FROM products WHERE url = ?', (url,))
            product_db_id = cursor.fetchone()[0]

        conn.close()
        return product_db_id

    def get_all_active_products(self) -> List[Tuple]:
        """Get all active products"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, url, product_id, name FROM products WHERE is_active = 1')
        products = cursor.fetchall()
        conn.close()
        return products

    def add_price_record(self, product_id: int, price: float, currency: str = 'USD', in_stock: bool = True):
        """Add a price record for a product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO price_history (product_id, price, currency, in_stock) VALUES (?, ?, ?, ?)',
            (product_id, price, currency, 1 if in_stock else 0)
        )
        conn.commit()
        conn.close()

    def get_latest_price(self, product_id: int) -> Optional[Tuple]:
        """Get the latest price for a product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT price, currency, in_stock, checked_date
            FROM price_history
            WHERE product_id = ?
            ORDER BY checked_date DESC
            LIMIT 1
        ''', (product_id,))
        result = cursor.fetchone()
        conn.close()
        return result

    def get_price_history(self, product_id: int, limit: int = 100) -> List[Tuple]:
        """Get price history for a product"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT price, currency, in_stock, checked_date
            FROM price_history
            WHERE product_id = ?
            ORDER BY checked_date DESC
            LIMIT ?
        ''', (product_id, limit))
        history = cursor.fetchall()
        conn.close()
        return history

    def add_notification(self, product_id: int, message: str, notification_type: str):
        """Add a notification record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO notifications (product_id, message, notification_type) VALUES (?, ?, ?)',
            (product_id, message, notification_type)
        )
        conn.commit()
        conn.close()

    def deactivate_product(self, product_id: int):
        """Deactivate a product (stop tracking)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE products SET is_active = 0 WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()
