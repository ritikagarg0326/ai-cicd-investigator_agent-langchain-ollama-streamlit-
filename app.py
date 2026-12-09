import streamlit as st

st.set_page_config(
    page_title="AI DevOps Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI DevOps Incident Investigation Agent")
st.markdown("Investigate Kubernetes incidents using AI.")

st.divider()

st.subheader("Incident Investigation")

namespace = st.text_input("Kubernetes Namespace", "default")

resource_name = st.text_input("Pod / Deployment Name")

incident = st.text_area(
    "Describe the incident",
    placeholder="Example: Pod is in CrashLoopBackOff..."
)

if st.button("Investigate Incident"):
    if not resource_name or not incident:
        st.warning("Please provide the resource name and incident details.")
    else:
        st.info("Investigation will start here.")