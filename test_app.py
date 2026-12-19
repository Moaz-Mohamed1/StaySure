"""Smoke test. Run from this folder with python test_app.py."""
from streamlit.testing.v1 import AppTest
from datetime import timedelta
from pathlib import Path
import joblib
import pandas as pd

app = AppTest.from_file("app.py",default_timeout=60).run()
assert not app.exception and not app.error
app.button[0].click().run()
assert not app.exception and not app.error
bundle = joblib.load(Path("models/hotel.joblib"))
arrival = app.date_input[1].value
row = dict(hotel="City Hotel", market_segment="Online TA", lead_time=30,
           nights=3,guests=2,previous_cancellations=0,arrival_date_month=arrival.strftime("%B"))
score = bundle["pipeline"].predict_proba(pd.DataFrame([row]))[0,1]
assert app.metric[0].value == f"{100*score:.1f} / 100"
print("UI matches direct model prediction:",app.metric[0].value)
next(x for x in app.number_input if x.label=="Adults").set_value(0)
app.button[0].click().run()
assert "guest" in app.error[0].value
app.date_input[2].set_value(arrival - timedelta(days=1))
app.button[0].click().run()
assert "Check-out" in app.error[0].value
app.date_input[2].set_value(arrival + timedelta(days=3))
next(x for x in app.number_input if x.label=="Adults").set_value(2)
next(x for x in app.number_input if x.label=="Previous cancellations").set_value(500)
app.button[0].click().run()
assert "maximum" in app.error[0].value
print("Passed: zero guests, reversed dates, excessive history.")
