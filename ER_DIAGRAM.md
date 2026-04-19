# Early Dropout Prediction System - ER Diagram

## Entity Relationship Diagram

```
+----------------+       +------------------+       +------------------+
|    students    |       |   performance    |       |   predictions    |
+----------------+       +------------------+       +------------------+
| id (PK)        |-------<| student_id (FK)  |-------<| student_id (FK)  |
| name (NN)      |       | id (PK)          |       | id (PK)          |
| age            |       | attendance       |       | risk_score       |
| branch         |       | marks            |       | risk_level       |
| created_at     |       | engagement       |       | prediction       |
+----------------+       | created_at       |       | explanation      |
                        +------------------+       | created_at       |
                                                    +------------------+
```

## Detailed ER Diagram with Cardinalities

```
+----------------+           +------------------+           +------------------+
|    students    | 1       |   performance    | N         |   predictions    |
+----------------+-----------+------------------+-----------+------------------+
| id (PK)        |-----------| student_id (FK)  |-----------| student_id (FK)  |
| name (NN)      |           | id (PK)          |           | id (PK)          |
| age            |           | attendance       |           | risk_score       |
| branch         |           | marks            |           | risk_level       |
| created_at     |           | engagement       |           | prediction       |
+----------------+           | created_at       |           | explanation      |
                              +------------------+           | created_at       |
                                                            +------------------+

Relationships:
students 1 ---- N performance
students 1 ---- N predictions
```

## ER Diagram with Data Types

```
+-----------------------------+
|          students           |
+-----------------------------+
| id: INTEGER (PK, AI)       |
| name: TEXT (NN)             |
| age: INTEGER                |
| branch: TEXT                |
| created_at: TIMESTAMP       |
+-----------------------------+
            |
            | 1:N
            |
+-----------------------------+
|        performance           |
+-----------------------------+
| id: INTEGER (PK, AI)       |
| student_id: INTEGER (FK)    |
| attendance: REAL            |
| marks: REAL                 |
| engagement: REAL            |
| created_at: TIMESTAMP       |
+-----------------------------+

+-----------------------------+
|        predictions           |
+-----------------------------+
| id: INTEGER (PK, AI)       |
| student_id: INTEGER (FK)    |
| risk_score: REAL            |
| risk_level: TEXT            |
| prediction: TEXT            |
| explanation: TEXT           |
| created_at: TIMESTAMP       |
+-----------------------------+
```

## Visual ER Diagram (ASCII Art)

```
    +-----------+        +--------------+        +--------------+
    |  students |        | performance  |        | predictions  |
    +-----------+        +--------------+        +--------------+
    |           |        |              |        |              |
    | PK id     |<-------| FK student_id|<-------| FK student_id|
    |    name   |        |   attendance |        |  risk_score  |
    |    age    |        |     marks    |        |  risk_level  |
    |   branch  |        | engagement  |        |  prediction  |
    |created_at |        |  created_at |        | explanation  |
    |           |        |              |        |  created_at  |
    +-----------+        +--------------+        +--------------+
         | 1                   | N                     | N
         +---------------------+-----------------------+
                                 |                       |
                                 +-----------+-----------+
                                             |
                                     +---------------+
                                     |   student_id   |
                                     +---------------+
```

## ER Diagram with Relationships Labeled

```
                +----------------+
                |    students    |
                +----------------+
                |   id (PK)      |
                |   name (NN)    |
                |   age          |
                |   branch       |
                |   created_at   |
                +----------------+
                     |
                     | has
                     | 1:N
                     |
        +------------+------------+
        |                         |
+-------v-------+         +-------v-------+
|  performance  |         |  predictions  |
+---------------+         +---------------+
| id (PK)       |         | id (PK)       |
| student_id(FK)|         | student_id(FK)|
| attendance    |         | risk_score    |
| marks         |         | risk_level    |
| engagement    |         | prediction    |
| created_at    |         | explanation   |
+---------------+         | created_at    |
                         +---------------+
```

## Business Rules in ER Diagram

```
+----------------+       +------------------+       +------------------+
|    students    |       |   performance    |       |   predictions    |
+----------------+       +------------------+       +------------------+
| id (PK)        |-------<| student_id (FK)  |-------<| student_id (FK)  |
| name (NN)      |       | id (PK)          |       | id (PK)          |
| age            |       | attendance (0-100)   |       | risk_score (0-100) |
| branch         |       | marks (0-100)         |       | risk_level (H/M/L) |
| created_at     |       | engagement (0-100)    |       | prediction (0/1) |
+----------------+       | created_at       |       | explanation (JSON)|
                        +------------------+       | created_at       |
                                                    +------------------+

Business Rules:
1. A student must have a name (NN = Not Null)
2. Performance metrics must be between 0-100
3. Risk score must be between 0-100
4. Risk level must be 'High', 'Medium', or 'Low'
5. Prediction must be 0 (Low Risk) or 1 (High Risk)
6. Explanation is stored as JSON array
```

## ER Diagram with Sample Data

```
+----------------+       +------------------+       +------------------+
|    students    |       |   performance    |       |   predictions    |
+----------------+       +------------------+       +------------------+
| 1 | John Doe   |-------<| 1 | 1 | 85 | 78 | 72 |<-------<| 1 | 1 | 25.5 | Low |
| 2 | Jane Smith |       | 2 | 1 | 82 | 75 | 70 |       | 2 | 2 | 85.0 | High|
| 3 | Mike Wilson |       | 3 | 2 | 65 | 45 | 30 |       +------------------+
+----------------+       | 4 | 2 | 70 | 48 | 35 |
                        +------------------+

Key:
students: id | name | age | branch | created_at
performance: id | student_id | attendance | marks | engagement | created_at  
predictions: id | student_id | risk_score | risk_level | prediction | explanation | created_at
```

## Normalized ER Diagram (3NF)

```
+----------------+      +------------------+      +------------------+
|    students    |      |   performance    |      |   predictions    |
+----------------+      +------------------+      +------------------+
| id (PK)        |      | id (PK)          |      | id (PK)          |
| name (NN)      |      | student_id (FK)   |      | student_id (FK)   |
| age            |      | attendance       |      | risk_score       |
| branch         |      | marks            |      | risk_level       |
| created_at     |      | engagement       |      | prediction       |
+----------------+      | created_at       |      | explanation      |
                        +------------------+      | created_at       |
                                                    +------------------+

Normalization Rules Applied:
1. 1NF: All attributes are atomic
2. 2NF: No partial dependencies
3. 3NF: No transitive dependencies

Functional Dependencies:
students.id -> students.name, students.age, students.branch, students.created_at
performance.id -> performance.student_id, performance.attendance, performance.marks, performance.engagement, performance.created_at
predictions.id -> predictions.student_id, predictions.risk_score, predictions.risk_level, predictions.prediction, predictions.explanation, predictions.created_at
```

## ER Diagram for Future Enhancements

```
+----------------+      +------------------+      +------------------+
|    students    |      |   performance    |      |   predictions    |
+----------------+      +------------------+      +------------------+
| id (PK)        |      | id (PK)          |      | id (PK)          |
| name (NN)      |      | student_id (FK)   |      | student_id (FK)   |
| age            |      | attendance       |      | risk_score       |
| branch         |      | marks            |      | risk_level       |
| created_at     |      | engagement       |      | prediction       |
+----------------+      | created_at       |      | explanation      |
                        +------------------+      | created_at       |
                                                    +------------------+
                                                            |
                                                            | 1:N
                                                            |
                                                +-------------------+
                                                |  interventions   |
                                                +-------------------+
                                                | id (PK)          |
                                                | prediction_id(FK)|
                                                | intervention_type|
                                                | description      |
                                                | status           |
                                                | created_at       |
                                                +-------------------+

Future Tables:
- users: For multi-user support
- interventions: To track intervention actions
- academic_terms: For term-based analysis
- audit_log: For change tracking
```
