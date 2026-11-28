import streamlit as st
from google import genai
from dotenv import load_dotenv
import time
import streamlit as st
import base64
import threading
import queue

import streamlit as st

image_file = "i2.jpg"

def set_background(image_file):

    with open(image_file, "rb") as image:
        encoded = base64.b64encode(image.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                linear-gradient(
                    rgba(8, 15, 28, 0.70),
                    rgba(8, 15, 28, 0.80)
                ),
                url("data:image/jpeg;base64,{encoded}");

            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

image_file = "i2.jpg"

set_background(image_file)




load_dotenv()

client = genai.Client()

st.set_page_config(
    page_title="Saif Travel Hub",
    page_icon="🚀",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #101B2D;
}

/* Main heading */
h1 {
    color: #36BFA3 !important;
}

/* Subheadings */
h2, h3 {
    color: #FFFFFF !important;
}

/* Normal text */
p, label, span {
    color: #FFFFFF;
}

/* Input boxes */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background-color: #1D3557 !important;
    color: white !important;
    border: 1px solid #36BFA3 !important;
    border-radius: 10px;
}

/* Select box */
.stSelectbox div[data-baseweb="select"] {
    background-color: #1D3557;
    color: white;
}

/* Text area */
.stTextArea textarea {
    background-color: #1D3557 !important;
    color: white !important;
    border: 1px solid #36BFA3 !important;
}

/* Radio buttons */
.stRadio label {
    color: white !important;
}

/* Checkboxes */
.stCheckbox label {
    color: white !important;
}

/* Buttons */
.stButton button {
    background-color: #36BFA3;
    color: #101B2D;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

/* Button hover */
.stButton button:hover {
    background-color: #269C85;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# Website content
st.title("✈️TRAVEL ASSISTANCE🌍")

st.subheader("Plan Your Dream Journey")

st.write("Tell us about your travel preferences.")

# Questions
st.markdown("### 1. What is your name?")
name = st.text_input("Enter your name")

st.markdown("### 2. Where do you want to travel?")
destination = st.text_input("Enter destination")

st.markdown("### 3. What is Your Arrival Location?")
arrival_location = st.text_input("Your Arrival Location : ")

st.markdown("### 4. Which Date are you Going?")
date = st.date_input("Enter Date of Arrival : ")

st.markdown("### 5. Number of Days of Travelling?")
days_nr = st.number_input("How Many Days Trip are you Planning ", min_value=1 , max_value=30)

st.markdown("### 6. What is your Travelling Mode?")
travel_mode = st.selectbox("Which Mode are you Prefer for Travelling : " , ["Bus","Train","Flight","Car","Bike"] , index=None , placeholder = "Please Enter Through Which You are Going to Travel" )

st.markdown("### 7. Which Type of Hotel Do You Prefer?")
hotel = st.selectbox("Which Type of Hotel are you Looking for : " , ["Luxury","Moderate","Budgeted"] ,index = None, placeholder = "Please Enter Your Hotel Type")

st.markdown("### 8. Tpye of Food You Prefer to Eat?")
food = st.multiselect("Which Type of Food you Eat : " , ["Vegetarian","Non-Vegiterian","Halal Food","Jain Food"])

st.markdown("### 9. Who are you travelling with?")
travelling_with = st.radio(
    "Select one",
    ["Solo", "Friends", "Family", "Partner"]
)

st.markdown("### 10. What is your travel budget?")
budget = st.selectbox(
    "Select your budget",
    ["Below ₹5,000", "₹5,000–₹20,000",
     "₹20,000–₹40,000", "₹50,000+"])



# =====================================================
# TRAVEL PLAN PROMPT
# =====================================================


prompt = f"""
Act as an expert AI travel planner. Create a personalized, practical,
and budget-friendly travel plan using the following details:

Name: {name}
Destination: {destination}
Starting Location: {arrival_location}
Travel Date: {date}
Duration: {days_nr} days
Travel Mode: {travel_mode}
Hotel Preference: {hotel}
Food Preference: {food}
Travelling With: {travelling_with}
Budget: {budget}

Present the answer in simple English using attractive headings and
short bullet points. Cover these 9 sections:

1. **Trip Overview:** Destination summary, duration and estimated cost.

2. **Transportation:** Best route, travel time, approximate fares and
local transport options.

3. **Day-Wise Itinerary:** Morning, afternoon and evening activities
for each day, including attractions and their travel order. Keep it
brief and realistic.

4. **Attractions & Activities:** Must-visit places, highlights and
approximate entry fees.

5. **Hotels:** Suitable recommendations with location, prices and
facilities matching the user's preference.

6. **Food & Restaurants:** Local dishes and suitable restaurants
according to the user's food preference.

7. **Budget Breakdown:** Show an INR table for transportation,
accommodation, food, activities/sightseeing, miscellaneous expenses
and total cost. Try to stay within the selected budget.

8. **Important Travel Information:** Weather, timings, local transport,
booking advice and useful local information.

9. **Travel Tips & Packing Checklist:** Essential items, safety advice
and things to remember.

IMPORTANT:
- Personalize all suggestions using the user's details.
- Give practical, realistic recommendations.
- Use approximate prices when exact prices are unavailable.
- Never invent prices, hotel details, timings or entry fees.
- Mention details that require verification.
- Avoid repetition and lengthy explanations.
- Make the plan useful to save and revisit during the trip.
- End with a short checklist.


"""

# =====================================================
# GENERATE MY TRAVEL PLAN
# =====================================================

if st.button("✈️ Generate My Travel Plan"):

    if not name.strip() or not destination.strip() or not arrival_location.strip():

        st.warning("Please fill in all required details.")

    else:

        st.success(f"Welcome {name}! Let's plan your dream trip.")

        st.markdown("---")

        st.markdown("# ✈️ Your Personalized Travel Plan")

        # Queue to receive Gemini response
        result_queue = queue.Queue()

        # Function to call Gemini in background
        def generate_trip():

            try:

                interaction = client.interactions.create(
                    model="gemini-3.6-flash",
                    input=prompt
                )

                result_queue.put(
                    ("success", interaction.output_text)
                )

            except Exception as e:

                result_queue.put(
                    ("error", str(e))
                )

        # Start Gemini request in background
        ai_thread = threading.Thread(
            target=generate_trip,
            daemon=True
        )

        ai_thread.start()

        # =================================================
        # COUNTDOWN AND LOADING ANIMATION
        # =================================================

        timer_box = st.empty()
        progress_bar = st.progress(0)
        loading_message = st.empty()

        messages = [
            "🔍 Analysing your travel preferences...",
            "🌍 Exploring beautiful destinations...",
            "🚆 Finding suitable transportation...",
            "🏨 Preparing hotel recommendations...",
            "🍽️ Discovering food experiences...",
            "🗺️ Creating your day-wise itinerary...",
            "💰 Calculating your estimated budget...",
            "✈️ Finalizing your dream journey..."
        ]

        countdown = 38

        start_time = time.time()

        result = None
        error = None

        message_index = 0

        while True:

            elapsed = int(time.time() - start_time)

            remaining = max(0, countdown - elapsed)

            # Check whether Gemini has finished
            try:

                status, response = result_queue.get_nowait()

                if status == "success":
                    result = response
                else:
                    error = response

                break

            except queue.Empty:
                pass

            # Display countdown
            if remaining > 0:

                timer_box.metric(
                    "⏳ AI Generation Countdown",
                    f"{remaining} Seconds"
                )

            else:

                timer_box.metric(
                    "⏳ Time Elapsed",
                    f"{elapsed} Seconds"
                )

            # Update progress
            progress_bar.progress(
                min(elapsed / countdown, 1.0)
            )

            # Change messages every 4 seconds
            message_index = min(
                elapsed // 4,
                len(messages) - 1
            )

            loading_message.info(
                messages[message_index]
            )

            time.sleep(0.2)

        # =================================================
        # DISPLAY FINAL RESULT
        # =================================================

        timer_box.empty()
        progress_bar.empty()
        loading_message.empty()

        if error:

            st.error("❌ Unable to generate your travel plan.")

            st.code(error)

        elif result:

            st.success("🎉 Your Travel Plan is Ready!")

            st.markdown("---")

            st.markdown(result)

            st.markdown("---")

            st.download_button(
                label="📥 Download My Travel Plan",
                data=result,
                file_name="My_Travel_Plan.md",
                mime="text/markdown"
            )

            st.balloons()

        else:

            st.warning(
                "Gemini returned an empty response. Please try again."
            )












