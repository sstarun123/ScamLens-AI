import json
import pandas as pd
import streamlit as st
from src.analyzer import analyse_message, load_model
from src.config import METRICS_FILE, COMPARISON_FILE

st.set_page_config(page_title="ScamLens AI", page_icon="🛡️", layout="wide")
st.markdown('''
<style>
.block-container {max-width:1120px; padding-top:1.8rem;}
.hero {padding:1.4rem 1.6rem; border-radius:16px; color:white;
background:linear-gradient(110deg,#101f3c,#17658b);}
</style>
''', unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🛡️ ScamLens AI</h1>'
            '<p>Explainable digital scam detection and message investigation</p></div>',
            unsafe_allow_html=True)
st.caption("Paste message text for an initial screening. Results are guidance only; "
           "they cannot prove whether a message is fraudulent.")

@st.cache_resource
def get_pipeline():
    return load_model()

try:
    pipeline = get_pipeline()
except Exception as error:
    st.error(str(error))
    st.info("Download the dataset and train the model first. See README.md.")
    st.stop()

tab1, tab2 = st.tabs(["🔍 Message investigation", "📊 Model evaluation"])
with tab1:
    message = st.text_area("Paste an SMS, WhatsApp message or email body",
        height=170, placeholder="Your bank account will be blocked today. Verify your OTP immediately...")
    if st.button("Analyse message", type="primary"):
        if not message.strip():
            st.warning("Please enter a message first.")
        else:
            result = analyse_message(message, pipeline)
            st.divider()
            st.subheader("Investigation report")
            c1,c2,c3 = st.columns(3)
            c1.metric("Raw ML prediction", result["ml_prediction"])
            c2.metric("Overall ScamLens assessment",
                      "Suspicious" if result["is_suspicious"] else "Likely legitimate")
            c3.metric("Heuristic risk score", f'{result["risk_score"]}/100')
            st.caption(f'Risk band: {result["risk_level"]}')
            if result["risk_level"] == "High" or result["is_suspicious"]:
                st.error("⚠️ Suspicious indicators detected. Do not share OTPs or make payments. Verify independently.")
            elif result["risk_level"] == "Medium":
                st.warning("⚠️ Some risk indicators detected. Verify the message carefully.")
            else:
                st.success("No strong configured risk indicators detected. This does not guarantee safety.")
            st.progress(result["risk_score"]/100)
            st.markdown(f'**Possible category:** {result["category"]}')
            st.markdown(f'**Explanation:** {result["explanation"]}')
            st.markdown("### Detected indicators")
            if result["indicators"]:
                for item in result["indicators"]:
                    with st.expander(f'{item["name"]} (+{item["points"]} points)', expanded=True):
                        st.write("**Matched phrases:** " + ", ".join(item["matched_phrases"]))
                        st.write(item["reason"])
                        st.info(item["advice"])
            else:
                st.write("No configured rule-based indicator matched this message.")
            st.markdown("### Safety recommendations")
            st.write("- Never share OTPs, passwords, PINs or CVVs.")
            st.write("- Do not transfer money because of an unexpected message.")
            st.write("- Avoid unexpected links and remote-access app requests.")
            st.write("- Verify through the organisation's official app, website or published phone number.")

with tab2:
    if METRICS_FILE.exists() and COMPARISON_FILE.exists():
        metrics = json.loads(METRICS_FILE.read_text(encoding="utf-8"))
        comparison = pd.read_csv(COMPARISON_FILE)
        st.metric("Selected model", metrics["selected_model"])
        st.write("**Selection rule:**", metrics["selection_rule"])
        st.dataframe(comparison, use_container_width=True, hide_index=True)
        st.bar_chart(comparison.set_index("model")[["spam_precision","spam_recall","spam_f1"]])
        st.caption("These are held-out test metrics from your training run.")
    else:
        st.info("Train the models first. The comparison report will appear here.")

st.divider()
st.subheader("About ScamLens AI")
st.write("The raw ML model predicts spam versus ham. The overall ScamLens assessment "
         "combines that prediction with transparent rule-based indicators. "
         "The risk score is heuristic, not a calibrated fraud probability.")
st.caption("Messages are analysed in memory and are not saved to a database. "
           "Do not enter real OTPs, passwords, PINs, CVVs or sensitive information.")
