# Crop Recommendation System

A Flask and scikit-learn web application that uses Random Forest models to recommend crops and estimate yield from environmental and soil parameters (location, rainfall, humidity, temperature, moisture, and pH), backed by MySQL.

## Features
- Admin authentication using Flask sessions and MD5 password verification
- Dataset validation and model training pipeline (`crop_model.pkl` and `yield_model.pkl`)
- Evaluation plot endpoints for accuracy and loss charts
- Crop and yield prediction workflow with fertilizer guidance mapping

## Tech Stack
- **Backend:** Python, Flask, Flask-MySQLdb, mysql-connector-python
- **ML & Visualization:** scikit-learn, pandas, NumPy, Matplotlib, seaborn
- **Database:** MySQL (`CropRecommendation`)
- **Frontend:** HTML, CSS, JavaScript, Flask templates

## Getting Started
1. Install MySQL Server and Workbench, create the `CropRecommendation` database, and create the `admin` and `user` tables.
2. Set environment variables (or update config) for your MySQL credentials and Flask secret key instead of keeping hardcoded secrets.
3. Place `train.csv` in the expected `Dataset/` path and install the Python dependencies.
4. Run the application:
   ```bash
   python app.py
   ''''
#Sample Output
   
   <img width="578" height="128" alt="image" src="https://github.com/user-attachments/assets/18e75234-33f5-484b-9f95-b73e584f2a6d" />
