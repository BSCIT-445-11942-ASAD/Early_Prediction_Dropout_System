#!/usr/bin/env python3
"""
Demo Script for Hackathon Presentation
Automated demonstration of the Early Dropout Prediction System
"""

import sys
import os
import time
import webbrowser
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

class DemoAutomation:
    def __init__(self):
        self.driver = None
        self.base_url = "http://127.0.0.1:5000"
        
    def setup_browser(self):
        """Setup Chrome browser for demo"""
        chrome_options = Options()
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--start-maximized")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("Browser setup complete")
            return True
        except Exception as e:
            print(f"Browser setup failed: {e}")
            return False
    
    def start_server(self):
        """Start the Flask server"""
        print("Starting Flask server...")
        os.system("start /B python app.py")
        time.sleep(3)  # Wait for server to start
    
    def navigate_to_dashboard(self):
        """Navigate to dashboard"""
        try:
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            print("Dashboard loaded successfully")
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Dashboard navigation failed: {e}")
            return False
    
    def demonstrate_prediction(self):
        """Demonstrate student prediction"""
        try:
            # Click on "New Prediction" button
            predict_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "New Prediction"))
            )
            predict_btn.click()
            
            # Fill in prediction form
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "name"))
            )
            
            # Sample student data
            demo_data = {
                "name": "Demo Student",
                "age": "20",
                "branch": "Computer Science",
                "attendance": "65",
                "marks": "45",
                "engagement": "30"
            }
            
            for field_id, value in demo_data.items():
                field = self.driver.find_element(By.ID, field_id)
                field.clear()
                field.send_keys(value)
                time.sleep(0.5)
            
            # Submit form
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_btn.click()
            
            # Wait for results
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "risk-indicator"))
            )
            
            print("Prediction completed successfully")
            time.sleep(3)
            return True
            
        except Exception as e:
            print(f"Prediction demo failed: {e}")
            return False
    
    def demonstrate_students_page(self):
        """Demonstrate students management"""
        try:
            # Navigate to students page
            students_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "View All Students"))
            )
            students_link.click()
            
            # Wait for students table
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "table"))
            )
            
            print("Students page loaded successfully")
            time.sleep(2)
            
            # Demonstrate search
            search_box = self.driver.find_element(By.ID, "searchInput")
            search_box.send_keys("Demo")
            time.sleep(2)
            
            # Clear search
            search_box.clear()
            time.sleep(1)
            
            return True
            
        except Exception as e:
            print(f"Students page demo failed: {e}")
            return False
    
    def demonstrate_export_features(self):
        """Demonstrate export functionality"""
        try:
            # Test export predictions
            export_predictions_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Export Predictions')]"))
            )
            export_predictions_btn.click()
            time.sleep(2)
            
            # Go back to dashboard
            self.driver.get(self.base_url)
            time.sleep(2)
            
            # Test export students
            export_students_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Export Students')]"))
            )
            export_students_btn.click()
            time.sleep(2)
            
            print("Export features demonstrated successfully")
            return True
            
        except Exception as e:
            print(f"Export demo failed: {e}")
            return False
    
    def demonstrate_import_features(self):
        """Demonstrate import functionality"""
        try:
            # Navigate to students page
            students_link = self.driver.find_element(By.LINK_TEXT, "View All Students")
            students_link.click()
            
            # Click import button
            import_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Import Students')]"))
            )
            import_btn.click()
            
            # Wait for import page
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
            
            print("Import page loaded successfully")
            time.sleep(3)
            
            return True
            
        except Exception as e:
            print(f"Import demo failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
        
        # Stop Flask server
        os.system("taskkill /f /im python.exe")
    
    def run_demo(self):
        """Run complete demonstration"""
        print("Starting Automated Demo...")
        print("=" * 50)
        
        try:
            # Start server
            self.start_server()
            
            # Setup browser
            if not self.setup_browser():
                return False
            
            # Demo steps
            demo_steps = [
                ("Navigate to Dashboard", self.navigate_to_dashboard),
                ("Demonstrate Prediction", self.demonstrate_prediction),
                ("Demonstrate Students Page", self.demonstrate_students_page),
                ("Demonstrate Export Features", self.demonstrate_export_features),
                ("Demonstrate Import Features", self.demonstrate_import_features)
            ]
            
            for step_name, step_func in demo_steps:
                print(f"\n[{time.strftime('%H:%M:%S')}] {step_name}...")
                if step_func():
                    print(f"  [SUCCESS] {step_name} completed")
                else:
                    print(f"  [FAILED] {step_name} failed")
            
            print("\n" + "=" * 50)
            print("Demo completed successfully!")
            return True
            
        except Exception as e:
            print(f"Demo failed: {e}")
            return False
        finally:
            self.cleanup()

def manual_demo_guide():
    """Provide manual demo instructions"""
    print("\nMANUAL DEMO GUIDE")
    print("=" * 50)
    
    steps = [
        "1. Start the server: python app.py",
        "2. Open browser: http://127.0.0.1:5000",
        "3. Show dashboard with statistics",
        "4. Click 'New Prediction' and fill form:",
        "   - Name: Demo Student",
        "   - Age: 20",
        "   - Branch: Computer Science",
        "   - Attendance: 65",
        "   - Marks: 45",
        "   - Engagement: 30",
        "5. Submit and show results with risk explanation",
        "6. Navigate to 'View All Students'",
        "7. Show search and filter features",
        "8. Demonstrate export functionality",
        "9. Show import page",
        "10. Highlight key features and benefits"
    ]
    
    for step in steps:
        print(f"  {step}")
    
    print("\nKEY POINTS TO HIGHLIGHT:")
    print("  - Real-time risk prediction")
    print("  - Explainable AI with detailed explanations")
    print("  - Color-coded risk indicators")
    print("  - Export/import capabilities")
    print("  - Responsive design")
    print("  - Ethical AI principles")

def main():
    """Main demo function"""
    print("EARLY DROPOUT PREDICTION SYSTEM - DEMO")
    print("=" * 50)
    
    choice = input("Choose demo type:\n1. Automated Demo\n2. Manual Demo Guide\nEnter choice (1 or 2): ")
    
    if choice == "1":
        demo = DemoAutomation()
        demo.run_demo()
    elif choice == "2":
        manual_demo_guide()
    else:
        print("Invalid choice. Exiting.")

if __name__ == "__main__":
    main()
