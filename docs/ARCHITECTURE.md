# AutoForenX – System Architecture

## Overview

AutoForenX uses a modular client-server
architecture integrating a web frontend,
Flask backend, machine-learning engine
and SQLite database.

## Architecture Diagram

![AutoForenX Architecture](<img width="1536" height="1024" alt="System Architecture" src="https://github.com/user-attachments/assets/a64bfd5a-92e5-43fd-8345-fe3ddd7f6df9" />
)

## Main Components

1. Frontend Dashboard
   - HTML, CSS and JavaScript
   - Vehicle monitoring
   - Alerts and graphs

2. Flask Backend
   - API handling
   - Data processing
   - Alert generation

3. Machine Learning Engine
   - Logistic Regression
   - Fuel anomaly detection
   - Prediction probability

4. Data Simulator
   - Simulated vehicle telemetry
   - Fuel, speed and temperature data

5. SQLite Database
   - User records
   - Telemetry data
   - Alert logs

6. Reporting System
   - PDF forensic reports
   - Email notifications

## System Workflow

1. Vehicle data is generated or supplied.
2. Flask receives and processes the data.
3. The ML model analyses fuel behaviour.
4. Smoke stability is evaluated.
5. Results and logs are stored.
6. The dashboard displays predictions and alerts.
7. PDF reports and service emails are generated.
