# README: Car Ads Data Analysis and Price Prediction with Machine Learning

## Overview

This project collects car advertisements for Honda HR-V vehicles from Leboncoin, processes and cleans the data, and applies multiple regression models to predict car prices. The models include Random Forest, Gradient Boosting, and XGBoost regressors. The script identifies underpriced cars by comparing actual prices to model predictions.

## Features

- Fetches and aggregates car ads data from all search result pages using the `lbc` API client.
- Extracts relevant attributes such as brand, model, year, mileage, fuel type, gearbox, seller type, and price.
- Cleans and encodes categorical variables for training machine learning models.
- Trains and evaluates three regression models: Random Forest, Gradient Boosting, and XGBoost.
- Calculates mean absolute percentage error (MAE%) for model performance evaluation.
- Identifies the 10 most underpriced vehicles according to the average prediction error across models.
- Optional CSV export of the collected data for offline use or further analysis.

## How It Works

### Data Collection

- Uses the `lbc` Python client to query Leboncoin for Honda HR-V cars sorted by price descending.
- Iterates through all pages to gather a complete dataset.
- Extracts key attributes for each ad, cleaning and converting values as needed (e.g., mileage string to integer, fuel type encoding).

### Data Preparation

- Converts import status, gearbox type, seller type, and energy (fuel) into numeric codes.
- Handles missing data and ensures numeric columns are suitable for regression input.

### Modeling and Prediction

- Uses the features \[`Year`, `Generation`, `Energy`, `Kilometers`, `Gearbox`, `SellerType`\] to predict the target variable `Price`.
- Trains three regressors individually:
  - Random Forest Regressor
  - Gradient Boosting Regressor
  - XGBoost Regressor with specific hyperparameters
- Prints the mean absolute error percentage for each model.
- Adds predictions and prediction errors to the dataset.
- Calculates the average error across all models to detect anomalies in price.

### Results

- Outputs the top 10 cars identified as significantly underpriced per the models.
- Models can optionally be returned for reuse.

## Dependencies

- `numpy`
- `pandas`
- `matplotlib`
- `scikit-learn`
- `xgboost`
- `lbc` (Leboncoin API client)
- `csv`
- `datetime`

Install dependencies with:


'''
pip install numpy pandas matplotlib scikit-learn xgboost lbc

'''


## Usage

Run the script directly:

'''python botG.py'''


The main data retrieval and analysis process starts with the `main()` function. Modify filtering or parameters in the `searchPageX` function if needed for other brands/models or search criteria.

## Customization

- Adjust search filters inside `searchPageX` to target different car brands, models, price ranges, or locations.
- Extend encoding functions (e.g., `encode_energy`) for more categories.
- Tune model hyperparameters or add other machine learning models as desired.

## Notes

- The code assumes good internet connectivity and access to the Leboncoin API.
- Proper API usage respecting terms of service is advised.
- Data collected is specific to Honda HR-V cars sorted by price descending but can be adapted.





