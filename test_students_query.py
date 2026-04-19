#!/usr/bin/env python3
import sqlite3

# Test the exact query used in students route
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=== TESTING STUDENTS QUERY ===")

students_data = cursor.execute('''
    SELECT s.*, 
           latest_pred.created_at as last_prediction,
           COUNT(p.id) as prediction_count,
           latest_pred.risk_score as latest_risk_score,
           latest_pred.risk_level as latest_risk_level
    FROM students s
    LEFT JOIN predictions p ON s.id = p.student_id
    LEFT JOIN predictions latest_pred ON s.id = latest_pred.student_id 
        AND latest_pred.id = (
            SELECT id FROM predictions 
            WHERE student_id = s.id 
            ORDER BY created_at DESC 
            LIMIT 1
        )
    GROUP BY s.id
    ORDER BY s.created_at DESC
''').fetchall()

print("\nStudents Data from Query:")
for student in students_data:
    print(f"Name: {student[1]}, Risk: {student[7] if student[7] else 'NULL'}%, Level: {student[8] if student[8] else 'NULL'}")

# Let's also check manually for Md Asad
print("\nManual check for Md Asad:")
cursor.execute('''
    SELECT s.name, p.risk_score, p.risk_level, p.created_at
    FROM students s 
    JOIN predictions p ON s.id = p.student_id 
    WHERE s.name = ?
    ORDER BY p.created_at DESC
    LIMIT 1
''', ('Md Asad',))

md_asad = cursor.fetchone()
if md_asad:
    print(f"Latest: Name: {md_asad[0]}, Risk: {md_asad[1]}%, Level: {md_asad[2]}, Date: {md_asad[3]}")

conn.close()
