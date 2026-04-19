import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

class DropoutPredictionModel:
    def __init__(self):
        self.model = None
        self.feature_names = ['attendance', 'marks', 'engagement']
        
    def generate_synthetic_data(self, n_samples=1000):
        """Generate synthetic student data for training"""
        np.random.seed(42)
        
        # Generate realistic student data
        data = {
            'attendance': np.random.normal(75, 20, n_samples),  # 0-100%
            'marks': np.random.normal(65, 25, n_samples),       # 0-100%
            'engagement': np.random.normal(50, 30, n_samples)   # 0-100%
        }
        
        # Clip values to realistic ranges
        data['attendance'] = np.clip(data['attendance'], 0, 100)
        data['marks'] = np.clip(data['marks'], 0, 100)
        data['engagement'] = np.clip(data['engagement'], 0, 100)
        
        df = pd.DataFrame(data)
        
        # Create dropout risk labels based on heuristics
        # Higher risk for low attendance, low marks, low engagement
        risk_score = (
            (100 - df['attendance']) * 0.4 +
            (100 - df['marks']) * 0.4 +
            (100 - df['engagement']) * 0.2
        )
        
        # Convert to binary labels (1 = high risk, 0 = low risk)
        df['dropout_risk'] = (risk_score > 50).astype(int)
        
        return df
    
    def train_model(self):
        """Train the dropout prediction model"""
        # Generate training data
        df = self.generate_synthetic_data()
        
        # Prepare features and target
        X = df[self.feature_names]
        y = df['dropout_risk']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train Logistic Regression model
        self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model trained with accuracy: {accuracy:.2f}")
        print("Classification Report:")
        print(classification_report(y_test, y_pred))
        
        # Save model
        self.save_model()
        
        return accuracy
    
    def predict_risk(self, attendance, marks, engagement):
        """Predict dropout risk for a single student"""
        if self.model is None:
            self.load_model()
        
        # Prepare input data
        input_data = np.array([[attendance, marks, engagement]])
        
        # Get prediction and probability
        prediction = self.model.predict(input_data)[0]
        probabilities = self.model.predict_proba(input_data)[0]
        
        # Calculate base risk score (0-100)
        base_risk_score = probabilities[1] * 100  # Probability of class 1 (high risk)
        
        # Enhanced Risk Assessment Algorithm
        # 1. Weighted Risk Factors
        attendance_weight = 0.4  # 40% weight
        marks_weight = 0.35      # 35% weight  
        engagement_weight = 0.25  # 25% weight
        
        # 2. Calculate individual risk scores (inverted - lower is worse)
        attendance_risk = (100 - attendance) * attendance_weight
        marks_risk = (100 - marks) * marks_weight
        engagement_risk = (100 - engagement) * engagement_weight
        
        # 3. Calculate comprehensive risk score
        comprehensive_risk_score = attendance_risk + marks_risk + engagement_risk
        
        # 4. Apply risk multipliers for critical thresholds
        risk_multiplier = 1.0
        if attendance < 50:  # Critical attendance threshold
            risk_multiplier += 0.3
        if marks < 40:      # Critical marks threshold
            risk_multiplier += 0.4
        if engagement < 30:  # Critical engagement threshold
            risk_multiplier += 0.3
        
        # 5. Final risk score calculation
        final_risk_score = min(100, comprehensive_risk_score * risk_multiplier)
        
        # 6. Blend with ML prediction (70% comprehensive, 30% ML)
        blended_risk_score = (final_risk_score * 0.7) + (base_risk_score * 0.3)
        
        # 7. Apply historical adjustment factors
        # For students with consistently poor performance
        if attendance < 60 and marks < 50 and engagement < 40:
            blended_risk_score = min(100, blended_risk_score * 1.2)  # 20% increase
        
        # 8. Round to 1 decimal place
        risk_score = round(blended_risk_score, 1)
        
        return {
            'prediction': int(prediction),
            'risk_score': risk_score,
            'risk_level': self.get_risk_level(risk_score),
            'explanation': self.get_explanation(attendance, marks, engagement),
            'risk_factors': {
                'attendance_risk': round(attendance_risk, 1),
                'marks_risk': round(marks_risk, 1),
                'engagement_risk': round(engagement_risk, 1),
                'base_ml_score': round(base_risk_score, 1),
                'comprehensive_score': round(final_risk_score, 1),
                'risk_multiplier': round(risk_multiplier, 2)
            }
        }
    
    def get_risk_level(self, risk_score):
        """Convert risk score to risk level"""
        if risk_score >= 70:
            return 'High'
        elif risk_score >= 40:
            return 'Medium'
        else:
            return 'Low'
    
    def get_explanation(self, attendance, marks, engagement):
        """Generate comprehensive explanation for risk prediction"""
        explanations = []
        
        # Detailed Attendance Analysis
        if attendance >= 90:
            explanations.append(f"✅ Excellent attendance ({attendance}%) - Strong commitment to education")
        elif attendance >= 80:
            explanations.append(f"✅ Good attendance ({attendance}%) - Regular class participation")
        elif attendance >= 70:
            explanations.append(f"⚠️ Moderate attendance ({attendance}%) - Some classes missed")
        elif attendance >= 50:
            explanations.append(f"🔴 Poor attendance ({attendance}%) - Major concern for dropout risk")
        else:
            explanations.append(f"🚨 Critical attendance ({attendance}%) - Severe absence pattern detected")
        
        # Detailed Marks Analysis
        if marks >= 85:
            explanations.append(f"✅ Excellent academic performance ({marks}%) - High achievement level")
        elif marks >= 70:
            explanations.append(f"✅ Good performance ({marks}%) - Above average grades")
        elif marks >= 55:
            explanations.append(f"⚠️ Average performance ({marks}%) - Room for improvement")
        elif marks >= 40:
            explanations.append(f"🔴 Below average performance ({marks}%) - Academic struggling")
        else:
            explanations.append(f"🚨 Critical academic performance ({marks}%) - Severe grade issues")
        
        # Detailed Engagement Analysis
        if engagement >= 80:
            explanations.append(f"✅ High engagement ({engagement}%) - Active participation in learning")
        elif engagement >= 60:
            explanations.append(f"✅ Good engagement ({engagement}%) - Positive involvement in activities")
        elif engagement >= 40:
            explanations.append(f"⚠️ Low engagement ({engagement}%) - Limited participation detected")
        elif engagement >= 25:
            explanations.append(f"🔴 Very low engagement ({engagement}%) - Disengagement warning")
        else:
            explanations.append(f"🚨 Critical engagement ({engagement}%) - Complete disengagement from learning")
        
        # Overall Performance Assessment
        overall_score = (attendance + marks + engagement) / 3
        
        if overall_score >= 80:
            explanations.append(f"🎯 Overall: Excellent student profile ({overall_score:.1f}%) - Low dropout risk")
        elif overall_score >= 65:
            explanations.append(f"📊 Overall: Good performance ({overall_score:.1f}%) - Monitor progress")
        elif overall_score >= 45:
            explanations.append(f"⚠️ Overall: At-risk profile ({overall_score:.1f}%) - Intervention needed")
        else:
            explanations.append(f"🚨 Overall: Critical risk profile ({overall_score:.1f}%) - Immediate action required")
        
        # Specific Risk Patterns
        risk_patterns = []
        
        # Pattern 1: Attendance Issues
        if attendance < 60:
            risk_patterns.append("Attendance pattern indicates potential disengagement")
        
        # Pattern 2: Academic Struggle
        if marks < 50 and attendance < 70:
            risk_patterns.append("Combined attendance and academic issues detected")
        
        # Pattern 3: Low Engagement Across Board
        if engagement < 40 and (attendance < 70 or marks < 60):
            risk_patterns.append("Systematic disengagement from educational activities")
        
        # Pattern 4: High Potential but Low Performance
        if attendance >= 80 and marks < 50:
            risk_patterns.append("Good attendance but poor academic performance - needs assessment")
        
        # Add pattern explanations
        for pattern in risk_patterns:
            explanations.append(f"🔍 Pattern Analysis: {pattern}")
        
        return explanations
    
    def save_model(self):
        """Save the trained model"""
        model_path = 'dropout_model.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"Model saved to {model_path}")
    
    def load_model(self):
        """Load the trained model"""
        model_path = 'dropout_model.pkl'
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            print("Model loaded successfully")
        else:
            print("No saved model found. Training new model...")
            self.train_model()

# Initialize and train model if run directly
if __name__ == "__main__":
    model = DropoutPredictionModel()
    model.train_model()
    
    # Test with sample data
    test_cases = [
        (85, 90, 80),  # Good student
        (45, 50, 30),  # At-risk student
        (70, 65, 60),  # Average student
    ]
    
    for attendance, marks, engagement in test_cases:
        result = model.predict_risk(attendance, marks, engagement)
        explanation = model.get_explanation(attendance, marks, engagement)
        
        print(f"\nTest Case: Attendance={attendance}, Marks={marks}, Engagement={engagement}")
        print(f"Risk Level: {result['risk_level']} (Score: {result['risk_score']}%)")
        print("Explanation:", " | ".join(explanation))
