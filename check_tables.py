#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Get all table names
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print('=== DATABASE TABLES ===')
for table in tables:
    print(f'\nTable: {table[0]}')
    
    # Get table schema
    cursor.execute(f'PRAGMA table_info({table[0]})')
    columns = cursor.fetchall()
    
    print('Columns:')
    for col in columns:
        print(f'  {col[1]} ({col[2]}) - PK: {col[5]}, NN: {col[3]}, Default: {col[4]}')

# Get foreign keys
print('\n=== FOREIGN KEYS ===')
for table in tables:
    cursor.execute(f'PRAGMA foreign_key_list({table[0]})')
    fks = cursor.fetchall()
    if fks:
        print(f'\nTable: {table[0]}')
        for fk in fks:
            print(f'  {fk[2]} -> {fk[3]}({fk[4]})')

conn.close()
