import pandas as pd
import pickle
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn import metrics


# Load datasets
calories = pd.read_csv("calories.csv")
exercise = pd.read_csv("exercise.csv")


# Combine data
data = pd.concat([exercise, calories["Calories"]], axis=1)


# Encode gender safely
data["Gender"] = data["Gender"].map({"male": 0, "female": 1})


# Features & target
X = data.drop(columns=["User_ID", "Calories"])
Y = data["Calories"]


# Train-test split
X_train, X_test, Y_train, Y_test = train_test_split(
X, Y, test_size=0.2, random_state=2
)


# Model
model = XGBRegressor()
model.fit(X_train, Y_train)


# Accuracy check
pred = model.predict(X_test)
mae = metrics.mean_absolute_error(Y_test, pred)
print("MAE:", mae)


# Save model
pickle.dump(model, open("model.pkl", "wb"))
print("Model saved successfully")