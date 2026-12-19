# StaySure | Hotel Cancellation Risk Manager
Project 36 · Binary classification · Streamlit · Python 3.12

A booking agent enters a reservation, gets a risk score, sees which inputs changed the score and decides whether to confirm with the guest. No sign-in, database or external API key is required. The model is included.

## Results at a glance

The notebook compares Logistic Regression, Random Forest and Gradient Boosting using forward-in-time validation. Random Forest achieved the best mean validation F1 and was selected before evaluating the later-booking test set.

| Held-out time-period test | Result |
|---|---:|
| F1 (cancellation class) | 0.556 |
| Precision | 0.405 |
| Recall | 0.889 |
| ROC AUC | 0.714 |
| Follow-up score threshold | 20 / 100 |

These results are for a retrospective educational demonstration, not a validated production decision system. A flag recommends human review and does not cancel a booking.

**Explore:** [Executed notebook](Hotel_ML_Project.ipynb) · [Project report (PDF)](reports/Project_Report.pdf) · [App walkthrough (MP4)](reports/Demo.mp4) · [Dataset attribution](data/README.md)

## تشغيل سريع على ويندوز
1. فك الضغط عن الفولدر كله. ثبّت Python 3.12 بنسخة 64 بت لو مش عندك.
2. افتح Start_Windows.bat. أول مرة هيعمل بيئة محلية ويحمّل المكتبات من الإنترنت. سيب النافذة مفتوحة.
3. لو المتصفح ما فتحش تلقائي افتح http://localhost:8501 أو الرابط اللي ظهر في النافذة.
4. جرّب البيانات الجاهزة واضغط Assess cancellation risk. بعد أي تعديل اضغط تاني. عشان تقفل السيرفر اضغط Ctrl+C.
5. للمراجعة السريعة افتح reports/Demo.mp4 ثم reports/Project_Report.pdf. افتح Notebook.html في المتصفح لقراءة الكود والنتائج من غير تثبيت برامج.

## Manual start
Run from the extracted StaySure folder in a terminal with Python 3.12. If Windows does not find python, use the full path to Python 3.12 for the first command.

Windows:
```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Linux or macOS:
```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Demo and checks
- Check a booking → City Hotel, Online travel agency, booking 18 Dec 2026, arrival 17 Jan 2027, departure 20 Jan 2027, 3 adults, 0 children, 0 previous cancellations. Expect about 35.4/100 and Follow up. These dates demonstrate the form, not an observed future outcome.
- Try a same-day departure or zero guests. Check that the app rejects the input.
- Model insights → validation means, later-period confusion matrix and permutation importance. About → scope and source.
- Run `python test_app.py` in the installed environment to check the form against a direct model call and three invalid inputs.
- The 20-point threshold was chosen by validation F1. It triggers many unnecessary follow-ups. The score is not calibrated. Do not automatically cancel or refuse any booking.

## Project map
- Hotel_ML_Project.ipynb — executed sections 01–08. Notebook.html is a read-only export.
- data/hotel_bookings.csv — unmodified source. No network access needed during scoring.
- models/hotel.joblib — trained preprocessing, classifier and supporting metadata. Only load trusted model files.
- app.py — Streamlit form, input checks, live prediction and model results.
- explain.py — shared single-feature replacement function, used by the notebook and app.
- assets/ — local styling and [hotel photograph via Unsplash](https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1400&q=85).
- reports/ — report, short silent walkthrough using actual app captures, and all nine validation configurations.

## Reproduce training (optional)
Activate the same environment, install JupyterLab with `python -m pip install jupyterlab`, then run `python -m jupyter lab` in this folder. Open Hotel_ML_Project.ipynb and choose Restart Kernel and Run All. Keep explain.py and data/ alongside the notebook. The run replaces the model and comparison CSV. Restart Streamlit after retraining. HTML, PDF and video represent the supplied run. Fitting times depend on hardware.

Training uses stays arriving and closed before 2017, with three forward validation windows. Test records are bookings created during 2017. Neither status field enters the feature matrix. The ending date truncates long-lead stays. Prior investigations viewed 2017 summaries. Use new records for an independent deployment audit. Prior cancellations must be known at booking. Historical records may include later edits and have no unique booking ID. Group bookings may receive extra weight.

## Deployment
Keep app.py, explain.py, requirements.txt, models/, assets/ and .streamlit/ together at the repository root. Select app.py and Python 3.12 on a Streamlit host, or use the manual start commands. Never upload .venv or secrets. The local application can be used offline after installing its dependencies. For online hosting, use Streamlit Community Cloud with branch `main`, entrypoint `app.py`, and Python 3.12.

## Dataset
[Hotel Booking Demand on Kaggle](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) · Nuno Antonio, Ana de Almeida and Luis Nunes, [Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126), Data in Brief 22 (2019), 41–49. Credit the original authors when reusing the data.
