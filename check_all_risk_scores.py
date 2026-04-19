#!/usr/bin/env python3
import sqlite3

# Comprehensive check of all risk scores across the system
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=== COMPREHENSIVE RISK SCORE ANALYSIS ===")

# 1. Check all predictions with risk scores
print("\n1. ALL PREDICTIONS:")
cursor.execute('''
    SELECT p.id, s.name, p.risk_score, p.risk_level, p.created_at
    FROM predictions p 
    JOIN students s ON p.student_id = s.id 
    ORDER BY p.created_at DESC
    LIMIT 10
''')
all_predictions = cursor.fetchall()

for pred in all_predictions:
    risk_score = pred[2] if pred[2] is not None else 'NULL'
    risk_level = pred[3] if pred[3] is not None else 'NULL'
    print(f"  ID: {pred[0]}, Name: {pred[1]}, Score: {risk_score}%, Level: {risk_level}, Date: {pred[4]}")

# 2. Check dashboard query specifically
print("\n2. DASHBOARD RECENT PREDICTIONS:")
cursor.execute('''
    SELECT p.*, s.name, s.branch 
    FROM predictions p 
    JOIN students s ON p.student_id = s.id 
    ORDER BY p.created_at DESC 
    LIMIT 10
''')
dashboard_preds = cursor.fetchall()

for pred in dashboard_preds:
    risk_score = pred[2] if pred[2] is not None else 'NULL'
    risk_level = pred[3] if pred[3] is not None else 'NULL'
    print(f"  ID: {pred[0]}, Name: {pred[5]}, Score: {risk_score}%, Level: {risk_level}")

# 3. Check students query
print("\n3. STUDENTS WITH LATEST PREDICTIONS:")
cursor.execute('''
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
    LIMIT 10
''')
students_data = cursor.fetchall()

for student in students_data:
    name = student[1]
    risk_score = student[7] if student[7] is not None else 'NULL'
    risk_level = student[8] if student[8] is not None else 'NULL'
    print(f"  Name: {name}, Latest Score: {risk_score}%, Latest Level: {risk_level}")

# 4. Check for NULL risk scores
print("\n4. NULL RISK SCORES:")
cursor.execute('SELECT COUNT(*) as count FROM predictions WHERE risk_score IS NULL')
null_count = cursor.fetchone()[0]
print(f"  Total NULL risk scores: {null_count}")

# 5. Check for invalid risk scores
print("\n5. INVALID RISK SCORES:")
cursor.execute('SELECT COUNT(*) as count FROM predictions WHERE risk_score < 0 OR risk_score > 100')
invalid_count = cursor.fetchone()[0]
print(f"  Total invalid risk scores: {invalid_count}")

# 6. Check risk score distribution
print("\n6. RISK SCORE DISTRIBUTION:")
cursor.execute('''
    SELECT 
        CASE 
            WHEN risk_score >= 70 THEN 'High (70-100%)'
            WHEN risk_score >= 40 THEN 'Medium (40-69%)'
            ELSE 'Low (0-39%)'
        END as range,
        COUNT(*) as count
    FROM predictions 
    WHERE risk_score IS NOT NULL
    GROUP BY range
    ORDER BY MIN(risk_score) DESC
''')
distribution = cursor.fetchall()

for range_info in distribution:
    print(f"  {range_info[0]}: {range_info[1]} students")

# 7. Check specific students for debugging
print("\n7. SPECIFIC STUDENT CHECK:")
test_students = ['Md Asad', 'Gulabi Kumar', 'Ankit Shirwasta']
for student_name in test_students:
    cursor.execute('''
        SELECT p.risk_score, p.risk_level, p.created_at
        FROM predictions p 
        JOIN students s ON p.student_id = s.id 
        WHERE s.name = ?
        ORDER BY p.created_at DESC 
        LIMIT 1
    ''', (student_name,))
    
    result = cursor.fetchone()
    if result:
        score = result[0] if result[0] is not None else 'NULL'
        level = result[1] if result[1] is not None else 'NULL'
        print(f"  {student_name}: Score={score}%, Level={level}, Date={result[2]}")
    else:
        print(f"  {student_name}: No predictions found")

conn.close()
print("\n=== ANALYSIS COMPLETE ===")
