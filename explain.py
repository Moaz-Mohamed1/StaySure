"""Compare one booking with one training reference value at a time."""
import pandas as pd

def explain(model, booking, reference):
    original = model.predict_proba(booking)[0, 1]
    changes = {}
    for column in booking:
        alternative = booking.copy()
        alternative[column] = reference[column]
        changes[column] = original - model.predict_proba(alternative)[0, 1]
    return pd.Series(changes).sort_values(key=abs, ascending=False)
