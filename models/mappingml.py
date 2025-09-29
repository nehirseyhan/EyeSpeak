import json
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import matplotlib.pyplot as plt
import joblib



def flatten_entry(entry):
    rec = {}
    rec["left_gaze_x"], rec["left_gaze_y"] = entry["left_gaze"]
    rec["right_gaze_x"], rec["right_gaze_y"] = entry["right_gaze"]
    lpx, lpy, lpz = entry["left_pupil_world_coord"]
    rpx, rpy, rpz = entry["right_pupil_world_coord"]
    rec["pupil_mean_x"] = (lpx + rpx) / 2
    rec["pupil_mean_y"] = (lpy + rpy) / 2
    rec["pupil_mean_z"] = (lpz + rpz) / 2
    rec["gaze_mean_x"] = (rec["left_gaze_x"] + rec["right_gaze_x"]) / 2
    rec["gaze_mean_y"] = (rec["left_gaze_y"] + rec["right_gaze_y"]) / 2
    rec["gaze_diff_x"] = abs(rec["left_gaze_x"] - rec["right_gaze_x"])
    rec["gaze_diff_y"] = abs(rec["left_gaze_y"] - rec["right_gaze_y"])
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
    ("poly", PolynomialFeatures(degree=2)),
    ("lr", LinearRegression())
])

pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
print(f"Test RMSE: {rmse:.2f} pixels")

joblib.dump(pipe, "gaze_poly2_linear_model.pkl")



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
    ("poly", PolynomialFeatures(degree=2)),
    ("lr", LinearRegression())
])

pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
print(f"Test RMSE: {rmse:.2f} pixels")

joblib.dump(pipe, "gaze_poly2_linear_model.pkl")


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
