from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
import sqlite3
import json
import csv
import io
import os
from datetime import datetime
from model import DropoutPredictionModel
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'dropout_prediction_secret_key_2026'

# Initialize ML model
ml_model = DropoutPredictionModel()

def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Create students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            branch TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create performance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            attendance REAL,
            marks REAL,
            engagement REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    ''')
    
    # Create predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            risk_score REAL,
            risk_level TEXT,
            prediction TEXT,
            explanation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def dashboard():
    """Main dashboard page"""
    conn = get_db_connection()
    
    # Get recent predictions
    recent_predictions = conn.execute('''
        SELECT p.*, s.name, s.branch 
        FROM predictions p 
        JOIN students s ON p.student_id = s.id 
        ORDER BY p.created_at DESC 
        LIMIT 10
    ''').fetchall()
    
    # Get statistics
    total_students = conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    total_predictions = conn.execute('SELECT COUNT(*) as count FROM predictions').fetchone()['count']
    
    high_risk_count = conn.execute('''
        SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'High'
    ''').fetchone()['count']
    
    # Calculate pending assessments (students without predictions)
    pending_assessments = conn.execute('''
        SELECT COUNT(*) as count FROM students s
        LEFT JOIN predictions p ON s.id = p.student_id
        WHERE p.id IS NULL
    ''').fetchone()['count']
    
    conn.close()
    
    return render_template('dashboard.html', 
                         recent_predictions=recent_predictions,
                         total_students=total_students,
                         total_predictions=total_predictions,
                         high_risk_count=high_risk_count,
                         pending_assessments=pending_assessments)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    conn = get_db_connection()
    
    if request.method == 'POST':
        try:
            # Get form data
            name = request.form.get('name', '').strip()
            age = request.form.get('age', '').strip()
            branch = request.form.get('branch', '').strip()
            attendance = float(request.form.get('attendance', 0))
            marks = float(request.form.get('marks', 0))
            engagement = float(request.form.get('engagement', 0))
            
            # Validate input
            if not name:
                flash('Student name is required', 'error')
                students = conn.execute('SELECT * FROM students ORDER BY created_at DESC').fetchall()
                conn.close()
                return render_template('predict.html', students=students)
            
            if not (0 <= attendance <= 100) or not (0 <= marks <= 100) or not (0 <= engagement <= 100):
                flash('All metrics must be between 0 and 100', 'error')
                students = conn.execute('SELECT * FROM students ORDER BY created_at DESC').fetchall()
                conn.close()
                return render_template('predict.html', students=students)
            
            # Get or create student
            cursor = conn.cursor()
            
            # Check if student exists
            cursor.execute('SELECT id FROM students WHERE name = ? AND (age = ? OR age IS NULL) AND (branch = ? OR branch IS NULL)', 
                          (name, int(age) if age else None, branch if branch else None))
            student = cursor.fetchone()
            
            if student:
                student_id = student['id']
            else:
                # Create new student
                cursor.execute('INSERT INTO students (name, age, branch) VALUES (?, ?, ?)',
                             (name, int(age) if age else None, branch if branch else None))
                student_id = cursor.lastrowid
            
            # Insert performance data
            cursor.execute('INSERT INTO performance (student_id, attendance, marks, engagement) VALUES (?, ?, ?, ?)',
                         (student_id, attendance, marks, engagement))
            
            # Make prediction
            result = ml_model.predict_risk(attendance, marks, engagement)
            
            # Save prediction
            cursor.execute('INSERT INTO predictions (student_id, risk_score, risk_level, prediction, explanation) VALUES (?, ?, ?, ?, ?)',
                         (student_id, result['risk_score'], result['risk_level'], result['prediction'], json.dumps(result['explanation'])))
            
            conn.commit()
            conn.close()
            
            # Pass current date to template
            current_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            return render_template('result.html', 
                                 student={'name': name, 'age': age, 'branch': branch},
                                 performance={'attendance': attendance, 'marks': marks, 'engagement': engagement},
                                 result=result,
                                 current_date=current_date)
            
        except Exception as e:
            flash(f'Error processing prediction: {str(e)}', 'error')
            # Get fresh connection for error case
            conn_error = get_db_connection()
            students = conn_error.execute('SELECT * FROM students ORDER BY created_at DESC').fetchall()
            conn_error.close()
            return render_template('predict.html', students=students)
    
    # GET request - get all students for dropdown
    students = conn.execute('SELECT * FROM students ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('predict.html', students=students)

@app.route('/students')
def students():
    """Show all students and their predictions"""
    conn = get_db_connection()
    
    students_data = conn.execute('''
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
    
    conn.close()
    
    return render_template('students.html', students=students_data)

@app.route('/student/<int:student_id>')
def student_detail(student_id):
    """Show detailed information for a specific student"""
    conn = get_db_connection()
    
    # Get student info
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('students'))
    
    # Get performance history
    performance_history = conn.execute('''
        SELECT * FROM performance 
        WHERE student_id = ? 
        ORDER BY created_at DESC
    ''', (student_id,)).fetchall()
    
    # Get prediction history
    prediction_history = conn.execute('''
        SELECT * FROM predictions 
        WHERE student_id = ? 
        ORDER BY created_at DESC
    ''', (student_id,)).fetchall()
    
    conn.close()
    
    return render_template('student_detail.html', 
                         student=student,
                         performance_history=performance_history,
                         prediction_history=prediction_history)

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['attendance', 'marks', 'engagement']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        attendance = float(data['attendance'])
        marks = float(data['marks'])
        engagement = float(data['engagement'])
        
        # Validate ranges
        if not (0 <= attendance <= 100) or not (0 <= marks <= 100) or not (0 <= engagement <= 100):
            return jsonify({'error': 'All values must be between 0 and 100'}), 400
        
        # Make prediction
        result = ml_model.predict_risk(attendance, marks, engagement)
        explanation = ml_model.get_explanation(attendance, marks, engagement)
        
        return jsonify({
            'success': True,
            'prediction': result,
            'explanation': explanation
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    conn = get_db_connection()
    
    stats = {
        'total_students': conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count'],
        'total_predictions': conn.execute('SELECT COUNT(*) as count FROM predictions').fetchone()['count'],
        'risk_distribution': {
            'High': conn.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'High'").fetchone()['count'],
            'Medium': conn.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'Medium'").fetchone()['count'],
            'Low': conn.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'Low'").fetchone()['count']
        }
    }
    
    conn.close()
    
    return jsonify(stats)

@app.route('/api/student/<int:student_id>/performance')
def api_student_performance(student_id):
    """API endpoint to get student's latest performance data"""
    conn = get_db_connection()
    
    # Get latest performance data
    performance = conn.execute('''
        SELECT attendance, marks, engagement, created_at
        FROM performance 
        WHERE student_id = ? 
        ORDER BY created_at DESC 
        LIMIT 1
    ''', (student_id,)).fetchone()
    
    conn.close()
    
    if performance:
        return jsonify({
            'performance': {
                'attendance': performance['attendance'],
                'marks': performance['marks'],
                'engagement': performance['engagement'],
                'created_at': performance['created_at']
            }
        })
    else:
        return jsonify({'performance': None})

@app.route('/student/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """Delete a single student"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Delete related records first (foreign key constraints)
        cursor.execute('DELETE FROM performance WHERE student_id = ?', (student_id,))
        cursor.execute('DELETE FROM predictions WHERE student_id = ?', (student_id,))
        
        # Delete student
        cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
        
        conn.commit()
        conn.close()
        
        flash('Student deleted successfully!', 'success')
        return redirect(url_for('students'))
        
    except Exception as e:
        flash(f'Error deleting student: {str(e)}', 'error')
        return redirect(url_for('students'))

@app.route('/students/bulk-delete', methods=['POST'])
def bulk_delete_students():
    """Delete multiple students"""
    try:
        student_ids = request.form.getlist('student_ids')
        
        if not student_ids:
            flash('No students selected for deletion', 'warning')
            return redirect(url_for('students'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        deleted_count = 0
        for student_id in student_ids:
            try:
                student_id = int(student_id)
                
                # Delete related records first
                cursor.execute('DELETE FROM performance WHERE student_id = ?', (student_id,))
                cursor.execute('DELETE FROM predictions WHERE student_id = ?', (student_id,))
                
                # Delete student
                cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
                deleted_count += 1
                
            except ValueError:
                continue
        
        conn.commit()
        conn.close()
        
        if deleted_count > 0:
            flash(f'Successfully deleted {deleted_count} students!', 'success')
        else:
            flash('No students were deleted', 'warning')
            
        return redirect(url_for('students'))
        
    except Exception as e:
        flash(f'Error deleting students: {str(e)}', 'error')
        return redirect(url_for('students'))

@app.route('/bulk-delete', methods=['GET', 'POST'])
def bulk_delete():
    """Bulk delete students via CSV file"""
    if request.method == 'GET':
        return render_template('bulk_delete.html')
    
    try:
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('bulk_delete'))
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('bulk_delete'))
        
        if not file.filename.endswith('.csv'):
            flash('Please upload a CSV file', 'error')
            return redirect(url_for('bulk_delete'))
        
        # Read CSV file
        csv_content = file.read().decode('utf-8')
        lines = csv_content.strip().split('\n')
        
        if len(lines) < 2:
            flash('CSV file is empty or only contains headers', 'error')
            return redirect(url_for('bulk_delete'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        deleted_count = 0
        not_found = []
        
        # Skip header line, process each student name
        for line in lines[1:]:
            student_name = line.strip()
            
            if student_name:  # Skip empty lines
                # Find student by exact name match
                cursor.execute('SELECT id FROM students WHERE name = ?', (student_name,))
                student = cursor.fetchone()
                
                if student:
                    student_id = student['id']
                    
                    # Delete related records first
                    cursor.execute('DELETE FROM performance WHERE student_id = ?', (student_id,))
                    cursor.execute('DELETE FROM predictions WHERE student_id = ?', (student_id,))
                    
                    # Delete student
                    cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
                    deleted_count += 1
                else:
                    not_found.append(student_name)
        
        conn.commit()
        conn.close()
        
        # Show results
        if deleted_count > 0:
            flash(f'Successfully deleted {deleted_count} students!', 'success')
        
        if not_found:
            flash(f'Students not found: {", ".join(not_found[:5])}{"..." if len(not_found) > 5 else ""}', 'warning')
        
        if deleted_count == 0:
            flash('No students were deleted. Check the names in your CSV file.', 'warning')
        
        return redirect(url_for('students'))
        
    except Exception as e:
        flash(f'Error processing CSV file: {str(e)}', 'error')
        return redirect(url_for('bulk_delete'))

@app.route('/export/students')
def export_students():
    """Export all students data as CSV"""
    conn = get_db_connection()
    
    # Get all students with their latest predictions
    students_data = conn.execute('''
        SELECT s.id, s.name, s.age, s.branch, s.created_at as registration_date,
               COUNT(p.id) as total_predictions,
               MAX(p.created_at) as last_prediction_date,
               MAX(p.risk_level) as latest_risk_level,
               MAX(p.risk_score) as latest_risk_score
        FROM students s
        LEFT JOIN predictions p ON s.id = p.student_id
        GROUP BY s.id
        ORDER BY s.name
    ''').fetchall()
    
    conn.close()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Student ID', 'Name', 'Age', 'Branch', 'Registration Date',
        'Total Predictions', 'Last Prediction Date', 'Latest Risk Level', 'Latest Risk Score'
    ])
    
    # Write data
    for student in students_data:
        writer.writerow([
            student['id'],
            student['name'],
            student['age'] or 'N/A',
            student['branch'] or 'N/A',
            student['registration_date'][:10] if student['registration_date'] else 'N/A',
            student['total_predictions'] or 0,
            student['last_prediction_date'][:10] if student['last_prediction_date'] else 'Never',
            student['latest_risk_level'] or 'N/A',
            f"{student['latest_risk_score']:.1f}%" if student['latest_risk_score'] else 'N/A'
        ])
    
    # Create file
    output.seek(0)
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'students_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/export/predictions')
def export_predictions():
    """Export all predictions data as CSV"""
    conn = get_db_connection()
    
    # Get all predictions with student details
    predictions_data = conn.execute('''
        SELECT p.id, p.risk_score, p.risk_level, p.prediction, p.created_at,
               s.name as student_name, s.branch, s.age,
               perf.attendance, perf.marks, perf.engagement
        FROM predictions p
        JOIN students s ON p.student_id = s.id
        JOIN performance perf ON p.student_id = perf.student_id
        ORDER BY p.created_at DESC
    ''').fetchall()
    
    conn.close()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Prediction ID', 'Student Name', 'Age', 'Branch',
        'Attendance', 'Marks', 'Engagement',
        'Risk Score', 'Risk Level', 'Prediction', 'Prediction Date'
    ])
    
    # Write data
    for pred in predictions_data:
        writer.writerow([
            pred['id'],
            pred['student_name'],
            pred['age'] or 'N/A',
            pred['branch'] or 'N/A',
            f"{pred['attendance']}%" if pred['attendance'] else 'N/A',
            f"{pred['marks']}%" if pred['marks'] else 'N/A',
            f"{pred['engagement']}%" if pred['engagement'] else 'N/A',
            f"{pred['risk_score']:.1f}%" if pred['risk_score'] else 'N/A',
            pred['risk_level'] or 'N/A',
            pred['prediction'] or 'N/A',
            pred['created_at'][:19] if pred['created_at'] else 'N/A'
        ])
    
    # Create file
    output.seek(0)
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'predictions_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/export/student/<int:student_id>')
def export_student_details(student_id):
    """Export detailed report for a specific student"""
    conn = get_db_connection()
    
    # Get student info
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    
    if not student:
        conn.close()
        flash('Student not found', 'error')
        return redirect(url_for('students'))
    
    # Get performance history
    performance_history = conn.execute('''
        SELECT attendance, marks, engagement, created_at
        FROM performance 
        WHERE student_id = ? 
        ORDER BY created_at DESC
    ''', (student_id,)).fetchall()
    
    # Get prediction history
    prediction_history = conn.execute('''
        SELECT risk_score, risk_level, prediction, explanation, created_at
        FROM predictions 
        WHERE student_id = ? 
        ORDER BY created_at DESC
    ''', (student_id,)).fetchall()
    
    conn.close()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write student info header
    writer.writerow(['STUDENT INFORMATION'])
    writer.writerow(['Name', student['name']])
    writer.writerow(['Age', student['age'] or 'N/A'])
    writer.writerow(['Branch', student['branch'] or 'N/A'])
    writer.writerow(['Registration Date', student['created_at'][:10] if student['created_at'] else 'N/A'])
    writer.writerow([])
    
    # Write performance history
    writer.writerow(['PERFORMANCE HISTORY'])
    writer.writerow(['Date', 'Attendance', 'Marks', 'Engagement', 'Overall Score'])
    
    for perf in performance_history:
        overall_score = (perf['attendance'] + perf['marks'] + perf['engagement']) / 3
        writer.writerow([
            perf['created_at'][:10] if perf['created_at'] else 'N/A',
            f"{perf['attendance']}%" if perf['attendance'] else 'N/A',
            f"{perf['marks']}%" if perf['marks'] else 'N/A',
            f"{perf['engagement']}%" if perf['engagement'] else 'N/A',
            f"{overall_score:.1f}%"
        ])
    
    writer.writerow([])
    
    # Write prediction history
    writer.writerow(['PREDICTION HISTORY'])
    writer.writerow(['Date', 'Risk Score', 'Risk Level', 'Prediction', 'Explanation'])
    
    for pred in prediction_history:
        explanation_text = pred['explanation'] if pred['explanation'] else 'N/A'
        # Clean up explanation for CSV
        if isinstance(explanation_text, str):
            try:
                explanations = json.loads(explanation_text)
                explanation_text = '; '.join(explanations) if explanations else 'N/A'
            except:
                explanation_text = explanation_text.replace('\n', '; ')
        
        writer.writerow([
            pred['created_at'][:19] if pred['created_at'] else 'N/A',
            f"{pred['risk_score']:.1f}%" if pred['risk_score'] else 'N/A',
            pred['risk_level'] or 'N/A',
            pred['prediction'] or 'N/A',
            explanation_text
        ])
    
    # Create file
    output.seek(0)
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    # Clean student name for filename
    safe_name = ''.join(c for c in student['name'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'student_report_{safe_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/export/bulk', methods=['POST'])
def export_bulk_students():
    """Export selected students as CSV"""
    student_ids = request.form.getlist('student_ids')
    
    if not student_ids:
        flash('No students selected for export', 'error')
        return redirect(url_for('students'))
    
    conn = get_db_connection()
    
    # Create placeholders for SQL IN clause
    placeholders = ','.join(['?' for _ in student_ids])
    
    # Get selected students
    students_data = conn.execute(f'''
        SELECT s.id, s.name, s.age, s.branch, s.created_at as registration_date,
               COUNT(p.id) as total_predictions,
               MAX(p.created_at) as last_prediction_date,
               MAX(p.risk_level) as latest_risk_level,
               MAX(p.risk_score) as latest_risk_score
        FROM students s
        LEFT JOIN predictions p ON s.id = p.student_id
        WHERE s.id IN ({placeholders})
        GROUP BY s.id
        ORDER BY s.name
    ''', student_ids).fetchall()
    
    conn.close()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Student ID', 'Name', 'Age', 'Branch', 'Registration Date',
        'Total Predictions', 'Last Prediction Date', 'Latest Risk Level', 'Latest Risk Score'
    ])
    
    # Write data
    for student in students_data:
        writer.writerow([
            student['id'],
            student['name'],
            student['age'] or 'N/A',
            student['branch'] or 'N/A',
            student['registration_date'][:10] if student['registration_date'] else 'N/A',
            student['total_predictions'] or 0,
            student['last_prediction_date'][:10] if student['last_prediction_date'] else 'Never',
            student['latest_risk_level'] or 'N/A',
            f"{student['latest_risk_score']:.1f}%" if student['latest_risk_score'] else 'N/A'
        ])
    
    # Create file
    output.seek(0)
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'bulk_students_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/import/students', methods=['GET', 'POST'])
def import_students():
    """Import students from CSV file"""
    if request.method == 'GET':
        return render_template('import.html')
    
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(request.url)
    
    if file and file.filename.endswith('.csv'):
        try:
            # Read CSV file
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_reader = csv.DictReader(stream)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            imported_count = 0
            errors = []
            
            for row_num, row in enumerate(csv_reader, 2):
                try:
                    name = row.get('Name', '').strip()
                    age = row.get('Age', '').strip()
                    branch = row.get('Branch', '').strip()
                    attendance = row.get('Attendance', '').strip()
                    marks = row.get('Marks', '').strip()
                    engagement = row.get('Engagement', '').strip()
                    
                    if not name:
                        errors.append(f"Row {row_num}: Name is required")
                        continue
                    
                    # Insert student
                    cursor.execute('''
                        INSERT INTO students (name, age, branch) VALUES (?, ?, ?)
                    ''', (name, int(age) if age.isdigit() else None, branch if branch else None))
                    
                    student_id = cursor.lastrowid
                    
                    # Insert performance data if provided
                    if attendance or marks or engagement:
                        attendance_val = float(attendance) if attendance and attendance.replace('.', '').isdigit() else 50.0
                        marks_val = float(marks) if marks and marks.replace('.', '').isdigit() else 50.0
                        engagement_val = float(engagement) if engagement and engagement.replace('.', '').isdigit() else 50.0
                        
                        # Clamp values to valid range
                        attendance_val = max(0, min(100, attendance_val))
                        marks_val = max(0, min(100, marks_val))
                        engagement_val = max(0, min(100, engagement_val))
                        
                        cursor.execute('''
                            INSERT INTO performance (student_id, attendance, marks, engagement) VALUES (?, ?, ?, ?)
                        ''', (student_id, attendance_val, marks_val, engagement_val))
                        
                        # Create automatic prediction
                        try:
                            result = ml_model.predict_risk(attendance_val, marks_val, engagement_val)
                            cursor.execute('''
                                INSERT INTO predictions (student_id, risk_score, risk_level, prediction, explanation) VALUES (?, ?, ?, ?, ?)
                            ''', (student_id, result['risk_score'], result['risk_level'], result['prediction'], json.dumps(result['explanation'])))
                        except Exception as pred_error:
                            errors.append(f"Row {row_num}: Prediction failed - {str(pred_error)}")
                    
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f"Row {row_num}: {str(e)}")
            
            conn.commit()
            conn.close()
            
            if errors:
                flash(f'Imported {imported_count} students with {len(errors)} errors: {"; ".join(errors[:3])}', 'warning')
            else:
                flash(f'Successfully imported {imported_count} students!', 'success')
                
        except Exception as e:
            flash(f'Error processing file: {str(e)}', 'error')
    else:
        flash('Please upload a CSV file', 'error')
    
    return redirect(url_for('students'))

@app.route('/export/pdf/<int:student_id>')
def export_student_pdf(student_id):
    """Generate PDF report for a student (simplified version)"""
    conn = get_db_connection()
    
    # Get student info
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    
    if not student:
        conn.close()
        flash('Student not found', 'error')
        return redirect(url_for('students'))
    
    # Get latest prediction
    latest_prediction = conn.execute('''
        SELECT * FROM predictions 
        WHERE student_id = ? 
        ORDER BY created_at DESC 
        LIMIT 1
    ''', (student_id,)).fetchone()
    
    # Get latest performance
    latest_performance = conn.execute('''
        SELECT * FROM performance 
        WHERE student_id = ? 
        ORDER BY created_at DESC 
        LIMIT 1
    ''', (student_id,)).fetchone()
    
    conn.close()
    
    # Create HTML content for PDF
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Report - {student['name']}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ text-align: center; border-bottom: 2px solid #007bff; padding-bottom: 20px; }}
            .section {{ margin: 20px 0; }}
            .info-row {{ margin: 10px 0; }}
            .risk-high {{ color: #dc3545; font-weight: bold; }}
            .risk-medium {{ color: #ffc107; font-weight: bold; }}
            .risk-low {{ color: #28a745; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Student Dropout Risk Report</h1>
            <h2>{student['name']}</h2>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="section">
            <h3>Student Information</h3>
            <div class="info-row"><strong>Age:</strong> {student['age'] or 'N/A'}</div>
            <div class="info-row"><strong>Branch:</strong> {student['branch'] or 'N/A'}</div>
            <div class="info-row"><strong>Registration Date:</strong> {student['created_at'][:10] if student['created_at'] else 'N/A'}</div>
        </div>
        
        <div class="section">
            <h3>Latest Performance</h3>
            <div class="info-row"><strong>Attendance:</strong> {latest_performance['attendance'] if latest_performance else 'N/A'}%</div>
            <div class="info-row"><strong>Marks:</strong> {latest_performance['marks'] if latest_performance else 'N/A'}%</div>
            <div class="info-row"><strong>Engagement:</strong> {latest_performance['engagement'] if latest_performance else 'N/A'}%</div>
        </div>
        
        <div class="section">
            <h3>Risk Assessment</h3>
            <div class="info-row">
                <strong>Risk Level:</strong> 
                <span class="risk-{latest_prediction['risk_level'].lower() if latest_prediction else 'unknown'}">
                    {latest_prediction['risk_level'] if latest_prediction else 'No Assessment'}
                </span>
            </div>
            <div class="info-row"><strong>Risk Score:</strong> {latest_prediction['risk_score'] if latest_prediction else 'N/A'}%</div>
            <div class="info-row"><strong>Last Assessment:</strong> {latest_prediction['created_at'][:19] if latest_prediction else 'Never'}</div>
        </div>
        
        <div class="section">
            <h3>Recommendations</h3>
            <p>Based on the risk assessment, please consider the following interventions:</p>
            <ul>
                <li>Regular monitoring of academic progress</li>
                <li>Counseling and mentorship programs</li>
                <li>Academic support services</li>
                <li>Engagement in extracurricular activities</li>
            </ul>
        </div>
    </body>
    </html>
    """
    
    # Create a simple HTML file (in production, you'd use a PDF library like WeasyPrint)
    output = io.BytesIO()
    output.write(html_content.encode('utf-8'))
    output.seek(0)
    
    # Clean student name for filename
    safe_name = ''.join(c for c in student['name'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
    
    return send_file(
        output,
        mimetype='text/html',
        as_attachment=True,
        download_name=f'student_report_{safe_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
    )

@app.route('/debug/pending')
def debug_pending():
    """Debug route to check pending assessments"""
    conn = get_db_connection()
    
    # Calculate pending assessments (students without predictions)
    pending_assessments = conn.execute('''
        SELECT COUNT(*) as count FROM students s
        LEFT JOIN predictions p ON s.id = p.student_id
        WHERE p.id IS NULL
    ''').fetchone()['count']
    
    # Get students without predictions
    students_without_predictions = conn.execute('''
        SELECT s.id, s.name, s.age, s.branch FROM students s
        LEFT JOIN predictions p ON s.id = p.student_id
        WHERE p.id IS NULL
    ''').fetchall()
    
    conn.close()
    
    return f"""
    <h1>Pending Assessments Debug</h1>
    <p><strong>Pending Count:</strong> {pending_assessments}</p>
    <h2>Students Without Predictions:</h2>
    <ul>
    {''.join([f'<li>ID: {s["id"]}, Name: {s["name"]}, Age: {s["age"]}, Branch: {s["branch"]}</li>' for s in students_without_predictions])}
    </ul>
    <a href="/">Back to Dashboard</a>
    """

@app.route('/export/pdf/dashboard')
def export_dashboard_pdf():
    """Generate dashboard summary as PDF/HTML"""
    conn = get_db_connection()
    
    # Get statistics
    total_students = conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    total_predictions = conn.execute('SELECT COUNT(*) as count FROM predictions').fetchone()['count']
    high_risk_count = conn.execute("SELECT COUNT(*) as count FROM predictions WHERE risk_level = 'High'").fetchone()['count']
    
    # Get recent predictions
    recent_predictions = conn.execute('''
        SELECT p.*, s.name, s.branch 
        FROM predictions p 
        JOIN students s ON p.student_id = s.id 
        ORDER BY p.created_at DESC 
        LIMIT 10
    ''').fetchall()
    
    conn.close()
    
    # Create HTML content
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard Summary Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ text-align: center; border-bottom: 2px solid #007bff; padding-bottom: 20px; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
            .stat-box {{ text-align: center; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }}
            .table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            .table th, .table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            .table th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Dropout Prediction System Dashboard</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="stats">
            <div class="stat-box">
                <h2>{total_students}</h2>
                <p>Total Students</p>
            </div>
            <div class="stat-box">
                <h2>{total_predictions}</h2>
                <p>Total Predictions</p>
            </div>
            <div class="stat-box">
                <h2>{high_risk_count}</h2>
                <p>High Risk Students</p>
            </div>
        </div>
        
        <h3>Recent Predictions</h3>
        <table class="table">
            <thead>
                <tr>
                    <th>Student Name</th>
                    <th>Branch</th>
                    <th>Risk Level</th>
                    <th>Risk Score</th>
                    <th>Date</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for pred in recent_predictions:
        risk_class = pred['risk_level'].lower()
        html_content += f"""
                <tr>
                    <td>{pred['name']}</td>
                    <td>{pred['branch'] or 'N/A'}</td>
                    <td class="risk-{risk_class}">{pred['risk_level']}</td>
                    <td>{pred['risk_score']:.1f}%</td>
                    <td>{pred['created_at'][:10]}</td>
                </tr>
        """
    
    html_content += """
            </tbody>
        </table>
    </body>
    </html>
    """
    
    output = io.BytesIO()
    output.write(html_content.encode('utf-8'))
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/html',
        as_attachment=True,
        download_name=f'dashboard_summary_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
    )

if __name__ == '__main__':
    # Initialize database
    init_database()
    
    # Load or train ML model
    try:
        ml_model.load_model()
    except:
        print("Training new ML model...")
        ml_model.train_model()
    
    print("Starting Dropout Prediction System...")
    print("Access the application at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
