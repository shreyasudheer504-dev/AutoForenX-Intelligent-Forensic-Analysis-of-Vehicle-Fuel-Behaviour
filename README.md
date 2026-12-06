# AutoForenX-Intelligent-Forensic-Analysis-of-Vehicle-Fuel-Behaviour
AutoForenX is an intelligent vehicle monitoring and forensic analysis system that uses machine learning to identify abnormal fuel behaviour. It analyses fuel level, speed, engine temperature, distance travelled and smoke emissions, and provides alerts, smoke stability checks, service requests, PDF reports and email communication in a web app.

## 📌 Problem Statement
Fuel theft, abnormal fuel consumption, vehicle performance issues, and engine-related problems can cause financial losses and reduce vehicle efficiency. Traditional monitoring methods make it difficult to identify these issues quickly. AutoForenX provides an automated system that analyzes vehicle parameters and detects suspicious activities using Machine Learning techniques.

## 🎯 Objectives
- Detect abnormal fuel consumption and possible fuel misuse.
- Identify sudden fuel level drops.
- Calculate and monitor vehicle mileage.
- Compare vehicle mileage with manufacturer specifications.
- Analyze engine smoke conditions.
- Monitor vehicle performance and maintenance requirements.
- Generate automated vehicle service reports.

## 💡 Motivation
- Increasing fuel prices and fuel misuse.
- Need to identify suspicious fuel consumption.
- Importance of vehicle performance monitoring.
- Early identification of possible fuel leakage.
- Automation of vehicle maintenance and forensic analysis.

## 📊 System Overview
- Web-based vehicle monitoring system.
- Machine Learning-based fuel spam detection.
- Real-time dashboard updates.
- Vehicle fuel and mileage analysis.
- Engine smoke condition monitoring.
- Automated service report generation.

## 🧾 System Parameters
**Vehicle Monitoring**
- Vehicle Speed – Current vehicle speed.
- Distance Travelled – Total distance covered.
- Fuel Level – Available fuel in the tank.
- Fuel Consumed – Amount of fuel consumed.
- Mileage – Distance travelled per unit of fuel.

**Fuel Spam Detection**
- Fuel consumption patterns.
- Mileage deviation.
- Average vehicle mileage.
- Abnormal mileage reduction.
- Probability of fuel spam.

**Engine Smoke Analysis**
- Black Smoke – Indicates possible incomplete combustion.
- White Smoke – Indicates possible engine or coolant-related issues.
- Blue Smoke – Indicates possible engine oil burning.

## ⚙️ Feature Engineering
- Mileage Calculation = Distance Travelled ÷ Fuel Consumed.
- Average Mileage Calculation.
- Mileage Deviation Analysis.
- Fuel Consumption Pattern Analysis.
- Sudden Fuel Drop Detection.
- Fuel Spam Probability Prediction using an 11-feature input vector.
- Classification into Normal, Suspected, and Detected categories.

## 🧹 Data Preprocessing
- Prepared and processed vehicle fuel data.
- Handled missing and inconsistent values.
- Encoded categorical features.
- Prepared input features for Machine Learning models.
- Applied class balancing during model evaluation.

## 🤖 Machine Learning Models Used
- Logistic Regression
- Decision Tree
- Random Forest
- Support Vector Machine (SVM)

**Final Model: Logistic Regression**
Reported model accuracies:
- Logistic Regression – 94%
- Decision Tree – 90%
- Random Forest – 92%
- Support Vector Machine – 91%

The Logistic Regression model is used to estimate the probability of fuel spam.

## 📈 Evaluation Metrics
- Accuracy
- Precision
- Recall
- F1 Score
- Confusion Matrix

## 🚘 Additional Features
- Dashboard refreshes every 5 seconds.
- Fuel leakage suspicion when a sudden fuel drop occurs without vehicle movement.
- Comparison with manufacturer mileage.
- Smoke analysis using the last five readings.
- Alert generation when three or more consecutive readings show high smoke levels.
- Vehicle service history and maintenance monitoring.
- Automated PDF service report generation.
- Email-based report delivery.
- OTP-based user registration with 60-second validation.

## 🛠️ Technologies Used
- Python
- Machine Learning
- Scikit-learn
- Flask
- SQLite
- HTML, CSS and JavaScript
- Google Colab / Jupyter Notebook
- VS Code
- Pickle
- ReportLab

## ✅ Conclusion
AutoForenX provides an intelligent approach to vehicle monitoring and forensic analysis. By combining Machine Learning-based fuel spam detection, mileage analysis, fuel level monitoring, and engine smoke analysis, the system helps identify abnormal vehicle conditions and possible fuel misuse. Automated alerts and service reports improve monitoring efficiency and support better vehicle maintenance.

## 🔮 Future Scope
- Integration with real-time IoT vehicle sensors.
- GPS-based vehicle tracking.
- Advanced fuel theft detection.
- Improved predictive maintenance.
- Mobile application development.
- Advanced Deep Learning-based vehicle analysis.
- Integration with live vehicle diagnostic systems.

## 👥 Team Members
- SHREYA SUDHEER U
- SALMANUL FARIS 
- SHEIZA MACKBOOL SHAFEEK PADATH 

## ▶️ How to Run the Project
1. Clone the GitHub repository.
2. Install the required dependencies.
-pip install -r requirements.txt
3. Run the Flask application.
-python app.py
4. Open the browser and access:
-http://127.0.0.1:5000/

**GitHub Repository:**  
https://github.com/shreyasudheer504-dev/fuel-spam-project
