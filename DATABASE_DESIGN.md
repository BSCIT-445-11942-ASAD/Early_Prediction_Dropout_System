# Early Dropout Prediction System - Database Design

## Overview
The Early Dropout Prediction System uses a relational database design with SQLite to store student information, performance metrics, and prediction results. The database follows a normalized structure to ensure data integrity and efficient querying.

## Tables

### 1. students
**Purpose**: Stores basic student demographic information

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique student identifier |
| name | TEXT | NOT NULL | Student's full name |
| age | INTEGER | NULLABLE | Student's age (optional) |
| branch | TEXT | NULLABLE | Academic branch/department (optional) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Registration timestamp |

**Sample Data:**
```
| id | name        | age | branch               | created_at          |
|----|-------------|-----|----------------------|---------------------|
| 1  | John Doe    | 20  | Computer Science     | 2024-01-15 10:30:00|
| 2  | Jane Smith  | 19  | Electrical Engineering| 2024-01-15 11:45:00|
```

### 2. performance
**Purpose**: Stores student performance metrics over time

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique performance record ID |
| student_id | INTEGER | FOREIGN KEY (students.id) | Reference to student |
| attendance | REAL | NULLABLE | Attendance percentage (0-100) |
| marks | REAL | NULLABLE | Academic marks percentage (0-100) |
| engagement | REAL | NULLABLE | Engagement level percentage (0-100) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Performance record timestamp |

**Sample Data:**
```
| id | student_id | attendance | marks | engagement | created_at          |
|----|-----------|------------|-------|------------|---------------------|
| 1  | 1         | 85.5       | 78.0  | 72.5       | 2024-01-15 10:35:00|
| 2  | 1         | 82.0       | 75.5  | 70.0       | 2024-02-15 10:30:00|
| 3  | 2         | 65.0       | 45.0  | 30.0       | 2024-01-15 11:50:00|
```

### 3. predictions
**Purpose**: Stores ML model predictions and risk assessments

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique prediction record ID |
| student_id | INTEGER | FOREIGN KEY (students.id) | Reference to student |
| risk_score | REAL | NULLABLE | Risk score percentage (0-100) |
| risk_level | TEXT | NULLABLE | Risk level (High/Medium/Low) |
| prediction | TEXT | NULLABLE | Raw prediction output |
| explanation | TEXT | NULLABLE | JSON array of explanations |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Prediction timestamp |

**Sample Data:**
```
| id | student_id | risk_score | risk_level | prediction | explanation | created_at          |
|----|-----------|------------|------------|------------|-------------|---------------------|
| 1  | 1         | 25.5       | Low        | 0          | ["Good performance"] | 2024-01-15 10:40:00|
| 2  | 2         | 85.0       | High       | 1          | ["Low attendance"]  | 2024-01-15 12:00:00|
```

### 4. sqlite_sequence
**Purpose**: SQLite system table for auto-increment tracking

| Column | Type | Description |
|--------|------|-------------|
| name | TEXT | Table name |
| seq | INTEGER | Last sequence value |

## Relationships

### One-to-Many Relationships
1. **students (1) -> performance (N)**
   - One student can have multiple performance records
   - Foreign key: performance.student_id -> students.id

2. **students (1) -> predictions (N)**
   - One student can have multiple predictions
   - Foreign key: predictions.student_id -> students.id

### Relationship Diagram
```
students (1) -----> (N) performance
    id PK               student_id FK
    
students (1) -----> (N) predictions  
    id PK               student_id FK
```

## Data Integrity

### Foreign Key Constraints
- `performance.student_id` must reference existing `students.id`
- `predictions.student_id` must reference existing `students.id`
- Cascade delete is NOT enabled to preserve historical data

### Data Validation
- `attendance`, `marks`, `engagement`: 0-100 range enforced at application level
- `risk_score`: 0-100 range enforced at application level
- `risk_level`: Enum values ('High', 'Medium', 'Low') enforced at application level

## Indexes
- Primary keys automatically indexed
- Foreign keys automatically indexed in SQLite
- Additional indexes could be added for:
  - `students.created_at` (for recent registrations)
  - `predictions.created_at` (for recent predictions)
  - `predictions.risk_level` (for filtering by risk level)

## Normalization

### First Normal Form (1NF) - COMPLIANT
- All columns contain atomic values
- No repeating groups
- Primary keys defined

### Second Normal Form (2NF) - COMPLIANT
- No partial dependencies on composite keys
- All non-key attributes depend on the entire primary key

### Third Normal Form (3NF) - COMPLIANT
- No transitive dependencies
- All non-key attributes depend only on the primary key

## Query Patterns

### Common Queries
1. **Student with latest prediction**
```sql
SELECT s.*, p.risk_score, p.risk_level, p.created_at as prediction_date
FROM students s
LEFT JOIN predictions p ON s.id = p.student_id
WHERE p.id = (
    SELECT MAX(id) FROM predictions WHERE student_id = s.id
)
```

2. **Dashboard statistics**
```sql
SELECT 
    COUNT(*) as total_students,
    (SELECT COUNT(*) FROM predictions) as total_predictions,
    (SELECT COUNT(*) FROM predictions WHERE risk_level = 'High') as high_risk_count
FROM students
```

3. **Students without predictions**
```sql
SELECT s.* FROM students s
LEFT JOIN predictions p ON s.id = p.student_id
WHERE p.id IS NULL
```

## Performance Considerations

### Optimization Strategies
1. **Indexing**: Proper indexing on foreign keys and frequently queried columns
2. **Query Optimization**: Use of JOINs and subqueries for complex data retrieval
3. **Data Types**: Appropriate data types (REAL for percentages, INTEGER for IDs)
4. **Connection Pooling**: Efficient database connection management

### Scalability
- **Current Design**: Supports 10,000+ students
- **Future Scaling**: Can be migrated to PostgreSQL/MySQL for enterprise use
- **Partitioning**: Could partition by date for large datasets

## Security

### Data Protection
1. **Input Validation**: Range checking for all numeric inputs
2. **SQL Injection Prevention**: Parameterized queries
3. **Data Privacy**: No sensitive personal information stored
4. **Access Control**: Application-level access controls

### Backup Strategy
- **Regular Backups**: SQLite file backups
- **Export Capability**: CSV export functionality
- **Data Recovery**: Import/export features for disaster recovery

## Future Enhancements

### Potential Additions
1. **users table**: For multi-user support
2. **interventions table**: To track intervention actions
3. **academic_terms table**: For term-based analysis
4. **audit_log table**: For change tracking

### Performance Improvements
1. **Materialized Views**: For complex aggregations
2. **Partitioning**: For large-scale deployments
3. **Caching**: Application-level caching for frequent queries
4. **Read Replicas**: For high-read scenarios
