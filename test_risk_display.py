#!/usr/bin/env python3
import sqlite3

# Test database connection and check risk scores
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=== RISK SCORE DISPLAY TEST ===")

# Check predictions table
cursor.execute("SELECT id, student_id, risk_score, risk_level, created_at FROM predictions LIMIT 5")
predictions = cursor.fetchall()

print("\nPredictions Table:")
for pred in predictions:
    print(f"ID: {pred[0]}, Student: {pred[1]}, Risk: {pred[2]}%, Level: {pred[3]}, Date: {pred[4]}")

# Check students with latest risk scores
cursor.execute('''
    SELECT s.name, s.id,
           MAX(p.risk_score) as latest_risk_score,
           MAX(p.risk_level) as latest_risk_level
    FROM students s
    LEFT JOIN predictions p ON s.id = p.student_id
    GROUP BY s.id
    ORDER BY s.id
    LIMIT 5
''')
students = cursor.fetchall()

print("\nStudents with Latest Risk Scores:")
for student in students:
    print(f"Name: {student[0]}, ID: {student[1]}, Risk: {student[2]}%, Level: {student[3]}")

# Check for NULL risk scores
cursor.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_score IS NULL")
null_risks = cursor.fetchone()[0]
print(f"\nNULL risk scores: {null_risks}")

# Check for risk scores outside 0-100 range
cursor.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_score < 0 OR risk_score > 100")
invalid_risks = cursor.fetchone()[0]
print(f"Invalid risk scores: {invalid_risks}")

conn.close()
