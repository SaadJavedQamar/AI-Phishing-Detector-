import json
from datetime import datetime
import streamlit as st
from groq import Groq

# --- CONFIG ---
MY_API_KEY = "USE_YOUR_GROQ_API_KEY_HERE"
client = Groq(api_key=MY_API_KEY)

LOG_FILE = "phishing_results.txt"

# --- PAGE SETTINGS ---
st.set_page_config(
    page_title="AI Phishing Detector",
    page_icon="🛡️",
    layout="centered"
)

st.title("🛡️ AI-Powered Phishing Email Detector")
st.markdown("Professional SOC Email Analysis Tool")
st.markdown("---")

# --- INPUT AREA ---
email_input = st.text_area(
    "📩 Paste Email Content Below:",
    height=250
)

analyze_button = st.button("🔍 Analyze Email")

# --- ANALYSIS ---
if analyze_button:

    if not email_input.strip():
        st.warning("⚠️ Please enter email content.")
    else:

        with st.spinner("Analyzing email..."):

            prompt = f"""
You are a professional SOC analyst.

Analyze the email below and determine:

1) Label: phishing or safe
2) Confidence: percentage from 0 to 100
3) Reason: short explanation why

Consider:
- Suspicious links
- Urgency or threats
- Credential requests
- Financial pressure
- Fake domains or impersonation

Return output in this JSON format only:

{{
  "label": "phishing or safe",
  "confidence": "number%",
  "reason": "short explanation"
}}

Email:
{email_input}
"""

            try:
                completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0,
                )

                response_text = completion.choices[0].message.content.strip()
                result = json.loads(response_text)

                # Add timestamp
                result["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # --- DISPLAY RESULTS ---
                st.markdown("## 📊 Analysis Result")

                if result["label"].lower() == "phishing":
                    st.error(f"🚨 PHISHING DETECTED")
                else:
                    st.success("✅ EMAIL IS SAFE")

                st.write(f"**Confidence:** {result['confidence']}")
                st.write(f"**Reason:** {result['reason']}")

                # --- SAVE LOG ---
                with open(LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(json.dumps(result, indent=4))
                    f.write("\n" + "="*60 + "\n")

                st.info("📁 Result saved to phishing_results.txt")

            except Exception as e:
                st.error(f"Error: {e}")

# --- FOOTER ---
st.markdown("---")
st.markdown(
    "<center><b>Developed by Saad Qamar 🛡️</b></center>",
    unsafe_allow_html=True
)
