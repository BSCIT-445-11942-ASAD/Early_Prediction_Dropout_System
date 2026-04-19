#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Check students count
cursor.execute('SELECT COUNT(*) as count FROM students')
students_count = cursor.fetchone()[0]
print(f'Total Students: {students_count}')

# Check predictions count
cursor.execute('SELECT COUNT(*) as count FROM predictions')
predictions_count = cursor.fetchone()[0]
print(f'Total Predictions: {predictions_count}')

# Check students without predictions
cursor.execute('''
    SELECT COUNT(*) as count FROM students s
    LEFT JOIN predictions p ON s.id = p.student_id
    WHERE p.id IS NULL
''')
pending_count = cursor.fetchone()[0]
print(f'Pending Assessments: {pending_count}')

# Show student details
cursor.execute('SELECT s.id, s.name, p.id as prediction_id FROM students s LEFT JOIN predictions p ON s.id = p.student_id')
students = cursor.fetchall()
print('\nStudent Details:')
for student in students:
    pred_status = "Yes" if student[2] else "No"
    print(f'ID: {student[0]}, Name: {student[1]}, Prediction: {pred_status}')

conn.close()
