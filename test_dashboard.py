#!/usr/bin/env python3
import sqlite3

# Test the dashboard query directly
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Get statistics like dashboard does
total_students = cursor.execute('SELECT COUNT(*) as count FROM students').fetchone()[0]
total_predictions = cursor.execute('SELECT COUNT(*) as count FROM predictions').fetchone()[0]
high_risk_count = cursor.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'High'").fetchone()[0]
pending_assessments = cursor.execute('''
    SELECT COUNT(*) as count FROM students s
    LEFT JOIN predictions p ON s.id = p.student_id
    WHERE p.id IS NULL
''').fetchone()[0]

print(f'Dashboard Stats:')
print(f'Total Students: {total_students}')
print(f'Total Predictions: {total_predictions}')
print(f'High Risk Count: {high_risk_count}')
print(f'Pending Assessments: {pending_assessments}')

conn.close()
