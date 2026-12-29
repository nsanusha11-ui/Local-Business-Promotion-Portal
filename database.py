
import os
import sqlite3

# Absolute database path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_database():
    conn = get_connection()

    try:
        # Users: customers, business owners and admins
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'customer'
                    CHECK(role IN ('customer', 'business_owner', 'admin')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Business listings
        conn.execute("""
            CREATE TABLE IF NOT EXISTS businesses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                location TEXT NOT NULL,
                contact TEXT,
                offer TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id)
                    REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Customer enquiries
        conn.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                business_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id)
                    REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (business_id)
                    REFERENCES businesses(id) ON DELETE CASCADE
            )
        """)

        # Useful indexes for searching
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_business_category
            ON businesses(category)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_business_location
            ON businesses(location)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_enquiry_business
            ON enquiries(business_id)
        """)

        conn.commit()
        print("LocalConnect database initialized successfully.")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
