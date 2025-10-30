import sqlite3
import hashlib

# Connect to SQLite database (creates if doesn't exist)
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

# Create users table (for bin users)
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bin_id TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
)
''')

# Create admins table
cursor.execute('''
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
)
''')

# Hash function
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Insert default admin
admin_password_hash = hash_password('admin123')
cursor.execute('INSERT OR IGNORE INTO admins (username, password_hash) VALUES (?, ?)', ('admin', admin_password_hash))

# Insert default users for bins (assuming bins 1-10, password 'user123')
for bin_id in range(1, 11):
    user_password_hash = hash_password('user123')
    cursor.execute('INSERT OR IGNORE INTO users (bin_id, password_hash) VALUES (?, ?)', (str(bin_id), user_password_hash))

# Commit and close
conn.commit()
conn.close()

print("Database initialized with default credentials.")
print("Admin: username='admin', password='admin123'")
print("Users: bin_id='1' to '10', password='user123'")