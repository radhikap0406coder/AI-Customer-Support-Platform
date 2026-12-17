
import pandas as pd

results = pd.DataFrame({
    "Model": ["Logistic Regression", "Linear SVM"],
    "Accuracy": [0.4988, 0.6031],
    "Macro F1": [0.51, 0.62],
    "Weighted F1": [0.50, 0.60]
})

print("\nMODEL COMPARISON")
print(results.to_string(index=False))

best_model = results.loc[results["Accuracy"].idxmax()]

print("\nBest Model:", best_model["Model"])
print("Best Accuracy:", best_model["Accuracy"])
