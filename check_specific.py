#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Check Md Asad specifically
cursor.execute('SELECT s.name, p.risk_score, p.risk_level FROM students s JOIN predictions p ON s.id = p.student_id WHERE s.name = ?', ('Md Asad',))
result = cursor.fetchall()

print('Md Asad Records:')
for row in result:
    print(f'Name: {row[0]}, Risk Score: {row[1]}, Risk Level: {row[2]}')

# Check all students with risk level mismatch
cursor.execute('''
    SELECT s.name, p.risk_score, p.risk_level
    FROM students s 
    JOIN predictions p ON s.id = p.student_id
    WHERE (
        (p.risk_score >= 70 AND p.risk_level != 'High') OR
        (p.risk_score >= 40 AND p.risk_score < 70 AND p.risk_level != 'Medium') OR
        (p.risk_score < 40 AND p.risk_level != 'Low')
    )
''')
mismatches = cursor.fetchall()

print('\nRisk Level Mismatches:')
for row in mismatches:
    print(f'Name: {row[0]}, Risk Score: {row[1]}, Risk Level: {row[2]}')

conn.close()
