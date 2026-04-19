# 🚀 How to Run Early Dropout Prediction System

## 📋 Prerequisites

### **Required Software:**
1. **Python 3.8+** (Recommended: Python 3.12)
2. **pip** (Python package manager)
3. **Git** (Optional, for version control)

### **Check Python Version:**
```bash
python --version
# OR
python3 --version
```

## 🔧 Installation Steps

### **Step 1: Navigate to Project Directory**
```bash
cd c:\Hackathon\dropout-system
```

### **Step 2: Install Dependencies**
```bash
pip install -r requirements.txt
```

### **Step 3: Initialize Database**
```bash
python check_db.py
```

### **Step 4: Train ML Model**
```bash
python model.py
```

## 🚀 Running the Application

### **Method 1: Direct Python Run**
```bash
python app.py
```

### **Method 2: Using Flask Development Server**
```bash
flask run
```

### **Method 3: Using Python Module**
```bash
python -m app
```

## 🌐 Accessing the Application

### **Local Development URL:**
```
http://localhost:5000
```

### **Alternative URLs:**
```
http://127.0.0.1:5000
http://0.0.0.0:5000
```

## 📱 Application Features

### **Main Pages:**
- **🏠 Dashboard**: `/` - Overview and statistics
- **🧠 Predict Risk**: `/predict` - New risk assessment
- **👥 Students**: `/students` - Student management
- **📤 Import**: `/import/students` - Bulk CSV import
- **🗑️ Bulk Delete**: `/bulk-delete` - CSV-based deletion

### **API Endpoints:**
- **POST** `/api/predict` - Real-time predictions
- **GET** `/api/stats` - System statistics
- **GET** `/api/student/<id>/performance` - Student data

## 🎯 Quick Start Guide

### **1. Launch the Application:**
```bash
cd c:\Hackathon\dropout-system
python app.py
```

### **2. Open Browser:**
- Navigate to `http://localhost:5000`

### **3. Add Students:**
- Go to `/import/students`
- Upload CSV file or use manual entry
- Sample CSV format:
```csv
Name,Age,Branch,Attendance,Marks,Engagement
John Doe,20,Computer Science,85,75,70
Jane Smith,19,Electronics,90,85,80
```

### **4. Make Predictions:**
- Go to `/predict`
- Enter student data
- View comprehensive risk assessment

### **5. View Results:**
- Check `/students` for all student risk scores
- Visit `/dashboard` for system overview
- Click on student names for detailed analysis

## 🔧 Troubleshooting

### **Common Issues:**

#### **❌ Port Already in Use:**
```bash
# Error: Address already in use
# Solution: Kill existing process or use different port
python app.py --port 5001
```

#### **❌ Module Not Found:**
```bash
# Error: ModuleNotFoundError
# Solution: Install missing dependencies
pip install flask pandas numpy scikit-learn
```

#### **❌ Database Issues:**
```bash
# Error: Database locked or missing
# Solution: Reinitialize database
python check_db.py
```

#### **❌ Model Not Trained:**
```bash
# Error: Model file not found
# Solution: Train the model
python model.py
```

### **Debug Mode:**
```bash
# Run with debug mode enabled
export FLASK_ENV=development
python app.py
```

### **Verbose Logging:**
```bash
# Run with detailed logging
python app.py --debug
```

## 🛠️ Development Setup

### **For Development:**
```bash
# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run in development mode
export FLASK_ENV=development
export FLASK_DEBUG=1
python app.py
```

### **Testing:**
```bash
# Run all tests
python -m pytest

# Run specific test
python test_prediction.py
```

## 📊 Project Structure

```
dropout-system/
├── app.py              # Main Flask application
├── model.py            # ML model implementation
├── database.db         # SQLite database (auto-created)
├── requirements.txt     # Python dependencies
├── static/            # CSS, JS, images
│   ├── style.css
│   └── script.js
├── templates/         # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── predict.html
│   ├── result.html
│   ├── students.html
│   └── import.html
└── *.py              # Utility scripts
```

## 🚀 Production Deployment

### **For Production:**
```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### **Environment Variables:**
```bash
export FLASK_ENV=production
export SECRET_KEY=your-secret-key
export DATABASE_URL=your-database-url
```

## 📞 Support

### **If You Face Issues:**
1. **Check Python version**: `python --version`
2. **Verify dependencies**: `pip list`
3. **Check database**: `python check_db.py`
4. **Test model**: `python model.py`
5. **Run debug**: `python app.py --debug`

### **Log Files:**
- **Application logs**: Console output
- **Database logs**: SQLite logs
- **Error logs**: Flask error handling

---

## 🎯 **QUICK START (3 Steps)**

### **Step 1: Install & Setup**
```bash
cd c:\Hackathon\dropout-system
pip install -r requirements.txt
python check_db.py
python model.py
```

### **Step 2: Run Application**
```bash
python app.py
```

### **Step 3: Access & Use**
```
Open: http://localhost:5000
1. Import students via CSV
2. Make predictions
3. View results dashboard
```

**🎉 Your Early Dropout Prediction System is now running!**
