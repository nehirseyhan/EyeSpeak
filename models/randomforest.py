

import json
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import mean_squared_error
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor
import joblib


def flatten_entry(entry):
    rec = {}

    rec["left_gaze_x"],  rec["left_gaze_y"]  = entry["left_gaze"]
    rec["right_gaze_x"], rec["right_gaze_y"] = entry["right_gaze"]
    lpx, lpy, lpz = entry["left_pupil_world_coord"]
    rpx, rpy, rpz = entry["right_pupil_world_coord"]
    rec["pupil_mean_x"] = (lpx + rpx) / 2
    rec["pupil_mean_y"] = (lpy + rpy) / 2
    rec["pupil_mean_z"] = (lpz + rpz) / 2

    rec["gaze_mean_x"] = (rec["left_gaze_x"]  + rec["right_gaze_x"])  / 2
    rec["gaze_mean_y"] = (rec["left_gaze_y"]  + rec["right_gaze_y"])  / 2
    rec["gaze_diff_x"] = abs(rec["left_gaze_x"]  - rec["right_gaze_x"])
    rec["gaze_diff_y"] = abs(rec["left_gaze_y"]  - rec["right_gaze_y"])
 
    rec["mouse_x"], rec["mouse_y"] = entry["mouse_position"]
    return rec

with open("data2.json") as f:
    raw = json.load(f)

df = pd.DataFrame([flatten_entry(e) for e in raw])

feature_cols = [
    "left_gaze_x", "left_gaze_y", "right_gaze_x", "right_gaze_y",
    "pupil_mean_x", "pupil_mean_y", "pupil_mean_z",
    "gaze_mean_x", "gaze_mean_y", "gaze_diff_x", "gaze_diff_y"
]
X = df[feature_cols]
y = df[["mouse_x", "mouse_y"]]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("rf", RandomForestRegressor(random_state=42))
])

param_grid = {
    "rf__n_estimators": [100, 200, 300],
    "rf__max_depth":    [5, 10, 20, None],
    "rf__max_features": ["auto", "sqrt"]
}

grid = GridSearchCV(
    pipe,
    param_grid,
    cv=5,
    scoring="neg_mean_squared_error",
    n_jobs=-1,
    verbose=1
)
grid.fit(X_train, y_train)

best = grid.best_estimator_
cv_rmse = np.sqrt(-grid.best_score_)
print("Best params:", grid.best_params_)
print(f"CV RMSE: {cv_rmse:.2f} pixels")

y_pred = best.predict(X_test)
test_rmse = np.sqrt(mean_squared_error(y_test, y_pred))
print(f"Test  RMSE: {test_rmse:.2f} pixels")

joblib.dump(best, "gaze_rf_model.pkl")

y_all_pred = best.predict(X)
errors = np.linalg.norm(y.values - y_all_pred, axis=1) 

print(f"Mean error: {errors.mean():.2f}")
print(f"95th percentile: {np.percentile(errors, 95):.2f}")
print(f"Max error: {errors.max():.2f}")

error_threshold = np.percentile(errors, 95)  
inlier_mask = errors < error_threshold

X_clean = X[inlier_mask]
y_clean = y[inlier_mask]

print(f"Removed {len(X) - len(X_clean)} outlier samples.")

X_train, X_test, y_train, y_test = train_test_split(
    X_clean, y_clean, test_size=0.2, random_state=42
)

pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("rf", RandomForestRegressor(
        n_estimators=200, max_depth=20, max_features="sqrt", random_state=42
    ))
])

pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
print(f"Retrained RMSE after outlier removal: {rmse:.2f} pixels")

true_x = y_test["mouse_x"].values
true_y = y_test["mouse_y"].values
pred_x = y_pred[:, 0]
pred_y = y_pred[:, 1]
errors = np.sqrt((true_x - pred_x)**2 + (true_y - pred_y)**2)

plt.figure(figsize=(8, 6))
plt.scatter(true_x, true_y, label="True", alpha=0.6)
plt.scatter(pred_x, pred_y, label="Predicted", alpha=0.6)
plt.title("True vs Predicted Mouse Positions")
plt.xlabel("X")
plt.ylabel("Y")
plt.legend()
plt.grid(True)
plt.axis("equal")
plt.show()


plt.figure(figsize=(8, 6))
for tx, ty, px, py in zip(true_x, true_y, pred_x, pred_y):
    plt.arrow(tx, ty, px - tx, py - ty, head_width=10, head_length=15,
              fc='red', ec='red', alpha=0.5, length_includes_head=True)

plt.title("Prediction Error Vectors (True → Predicted)")
plt.xlabel("X")
plt.ylabel("Y")
plt.grid(True)
plt.axis("equal")
plt.show()

plt.figure(figsize=(8, 4))
plt.hist(errors, bins=30, color="purple", alpha=0.7)
plt.title("Distribution of Prediction Errors (Pixel Distance)")
plt.xlabel("Error (pixels)")
plt.ylabel("Frequency")
plt.grid(True)
plt.show()

print(f"Mean error: {errors.mean():.2f} pixels")
print(f"Median error: {np.median(errors):.2f} pixels")
print(f"Max error: {errors.max():.2f} pixels")

from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

true_x = y_test["mouse_x"].values
true_y = y_test["mouse_y"].values
pred_x = y_pred[:, 0]
pred_y = y_pred[:, 1]
errors = np.sqrt((true_x - pred_x)**2 + (true_y - pred_y)**2)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"RMSE: {rmse:.2f} px")
print(f"MAE:  {mae:.2f} px")
print(f"R²:   {r2:.4f}")
print("Quantiles of error (px):")
print(pd.Series(errors).quantile([0.25, 0.5, 0.75, 0.9, 0.95, 0.99]))

plt.figure(figsize=(8, 4))
plt.hist(errors, bins=30, color="slateblue", alpha=0.8, edgecolor="black")
plt.title("Error Distribution (Euclidean Distance in Pixels)")
plt.xlabel("Prediction Error (pixels)")
plt.ylabel("Count")
plt.grid(True)
plt.tight_layout()
plt.show()

sorted_errors = np.sort(errors)
cdf = np.arange(len(errors)) / len(errors)

plt.figure(figsize=(6, 4))
plt.plot(sorted_errors, cdf, color="green")
plt.title("Cumulative Distribution of Prediction Error")
plt.xlabel("Error (pixels)")
plt.ylabel("Cumulative Probability")
plt.axvline(50, color="red", linestyle="--", label="50 px threshold")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

plt.figure(figsize=(6, 6))
plt.scatter(true_x, true_y, c='blue', label='True', alpha=0.6)
plt.scatter(pred_x, pred_y, c='orange', label='Predicted', alpha=0.6)
plt.title("Mouse Positions: True vs Predicted")
plt.xlabel("X")
plt.ylabel("Y")
plt.legend()
plt.axis("equal")
plt.grid(True)
plt.tight_layout()
plt.show()

y_test_np = y_test.values
y_pred_np = y_pred 

y_train_pred = best.predict(X_train)
y_train_np = y_train.values


plt.figure(figsize=(10, 8))

plt.scatter(y_train_np[:, 0], y_train_np[:, 1], color='blue', alpha=0.4, label='Actual Mouse Positions')

plt.scatter(y_train_pred[:, 0], y_train_pred[:, 1], color='green', alpha=0.7,
            label='Predicted (Train)', marker='x')

plt.xlabel("X Position")
plt.ylabel("Y Position")
plt.title("Actual vs Predicted Mouse Positions (Random Forest)")
plt.legend()
plt.grid(True)
plt.axis("equal")
plt.show()