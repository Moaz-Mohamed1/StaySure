"""StaySure – run with python -m streamlit run app.py"""
from datetime import date, timedelta
from pathlib import Path
import base64
import calendar
import joblib
import pandas as pd
import streamlit as st
from explain import explain

st.set_page_config(page_title="StaySure | Reservations", page_icon="🏨", layout="wide")
ROOT = Path(__file__).parent

@st.cache_resource
def load_model():
    return joblib.load(ROOT / "models/hotel.joblib")

try:
    data = load_model()
except Exception:
    st.error("Could not load models/hotel.joblib. Check the project folder and install requirements.txt.")
    st.stop()

model = data["pipeline"]
labels = {"lead_time":"Days before arrival", "hotel":"Hotel type", "market_segment":"Booking segment",
          "guests":"Guests", "nights":"Nights", "arrival_date_month":"Arrival month",
          "previous_cancellations":"Previous cancellations"}
segments = {"Online TA":"Online travel agency", "Offline TA/TO":"Travel agent or tour operator",
            "Complementary":"Complimentary stay"}
photo = base64.b64encode((ROOT / "assets/hotel.jpg").read_bytes()).decode()
st.markdown((ROOT / "assets/style.html").read_text(encoding="utf8").replace("PHOTO",photo),unsafe_allow_html=True)

def show_result(row):
    booking = pd.DataFrame([row],columns=data["columns"])
    score = model.predict_proba(booking)[0,1]
    follow = score >= data["threshold"]
    st.divider()
    a,b = st.columns([1,2])
    a.metric("Cancellation risk score", f"{score*100:.1f} / 100")
    if follow:
        b.warning("Follow up · Contact the guest to confirm their plans.")
    else:
        b.success("Standard check-in · Use the usual confirmation process.")
    st.caption(f"Last submitted booking · {row['guests']} guests · {row['nights']} nights · {row['lead_time']} days before arrival. Submit again after editing.")
    st.caption(f"Follow-up threshold: {100*data['threshold']:.0f} points. This score is not a verified probability. Never cancel automatically.")
    st.subheader("What influenced this score?")
    st.caption("Each row compares this booking with the same booking after changing just one detail. Positive values raise the score.")
    delta = 100 * explain(model,booking,data["reference"])
    key = delta.index[0]
    if abs(delta[key]) >= 0.05:
        direction = "higher" if delta[key] > 0 else "lower"
        st.write(f"**{labels[key]}** had the largest effect. The score was {abs(delta[key]):.1f} points {direction} with {row[key]} instead of {data['reference'][key]}.")
    effects = pd.DataFrame({"Booking detail":[labels[c] for c in delta.index],
        "Entered":[str(row[c]) for c in delta.index],
        "Training reference":[str(data["reference"][c]) for c in delta.index],
        "Score change":[f"{v:+.1f} pts" for v in delta]})
    st.dataframe(effects, hide_index=True, width="stretch")
    st.caption("Reference = training median or most common category. Differences are not additive or evidence of cause.")

def booking_form():
    st.subheader("Reservation details")
    today = date.today()
    with st.form("reservation"):
        a,b,c = st.columns(3)
        booked = a.date_input("Booking date",today,format="DD/MM/YYYY")
        arrival = b.date_input("Check-in",today+timedelta(days=30),format="DD/MM/YYYY")
        departure = c.date_input("Check-out",today+timedelta(days=33),format="DD/MM/YYYY")
        hotel = a.selectbox("Hotel type",["City Hotel","Resort Hotel"])
        segment = b.selectbox("Booking segment",data["segments"],index=data["segments"].index("Online TA"),
                              format_func=lambda x: segments.get(x,x))
        prior = c.number_input("Previous cancellations",min_value=0,value=0,step=1)
        adults = a.number_input("Adults",min_value=0,value=2,step=1)
        children = b.number_input("Children and infants",min_value=0,value=0,step=1)
        c.write("")
        run = c.form_submit_button("Assess cancellation risk",type="primary",use_container_width=True)
    if not run:
        st.caption("Use the guest’s booking history as of the booking date. No names or contact details needed.")
        return
    if not booked or not arrival or not departure or booked > arrival or departure <= arrival:
        st.error("Check-in must be on or after booking. Check-out must be after check-in.")
        return
    if adults + children == 0:
        st.error("Add at least one guest.")
        return
    row = {"hotel":hotel,"market_segment":segment,"guests":adults+children,"previous_cancellations":prior,
           "lead_time":(arrival-booked).days, "nights":(departure-arrival).days,
           "arrival_date_month":calendar.month_name[arrival.month]}
    for key, limit in data["limits"].items():
        if row[key] > limit:
            st.error(f"{labels[key]} exceeds the training maximum of {limit:g}. Please review manually.")
            return
    show_result(row)

def insights():
    st.subheader("Later bookings · 2017")
    st.write(f"{data['name']}  ·  {data['train_size']:,} training records  ·  {data['test_size']:,} test bookings")
    for col,key in zip(st.columns(4),["F1","Precision","Recall","ROC AUC"]):
        col.metric(key, f"{data['metrics'][key]:.3f}")
    tn, fp, fn, tp = data["cm"].ravel()
    st.write(f"Caught {tp:,} of {tp+fn:,} cancellations. Of {tp+fp:,} flags, {fp:,} were false alarms.")
    left,right = st.columns(2)
    left.markdown("**Actual rows · Predicted columns**")
    left.table(pd.DataFrame(data["cm"],index=["Kept","Cancelled"],columns=["No flag","Flag"]))
    right.markdown("**Best validation F1**")
    right.table(data["comparison"].round(3))
    st.caption("Each model uses its best validation threshold. Test metrics use that threshold.")
    st.subheader("Global feature importance")
    st.bar_chart(data["importance"].rename(index=labels),horizontal=True,color="#00766b")
    st.caption("Mean drop in F1 when shuffling each field. A negative value means shuffling helped on this sample.")

booking, performance, about = st.tabs(["Check a booking","Model insights","About"])
with booking:
    booking_form()
with performance:
    insights()
with about:
    st.subheader("Hotel Cancellation Risk Manager")
    st.write("StaySure helps a reservations team prioritize confirmation calls. Enter dates, party size, hotel type, booking segment and the guest’s prior cancellation count.")
    st.write("The model learns from two Portuguese hotels with arrivals in 2015–17. Records may include edits made after booking. Performance may change with new seasons, policies or locations.")
    st.write("This classroom demonstration does not store reservations, contact guests or change bookings. Review flags manually.")
    st.markdown("[Hotel Booking Demand on Kaggle](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) · [Original study](https://doi.org/10.1016/j.dib.2018.11.126)")
