
import streamlit as st

from app.services.kubernetes_service import KubernetesService
from app.agents.investigator import IncidentInvestigator


st.set_page_config(
    page_title="AI DevOps Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI DevOps Incident Investigation Agent")

st.caption(
    "AI-powered Kubernetes incident investigation "
    "using LangChain and Ollama"
)

st.divider()

# Kubernetes connection
st.subheader("Kubernetes Cluster")

namespace = st.text_input(
    "Kubernetes Namespace",
    value="hotstar"
)

if st.button("Load Pods", type="primary"):

    try:
        with st.spinner("Connecting to Kubernetes..."):

            kube_service = KubernetesService()

            pods = kube_service.get_pods(namespace)

            if isinstance(pods, dict) and "error" in pods:
                st.error(pods["error"])
                st.session_state["pods"] = []

            else:
                st.session_state["pods"] = pods
                st.session_state["namespace"] = namespace

                st.success(
                    f"Successfully retrieved {len(pods)} pods."
                )

    except Exception as error:
        st.error(f"Kubernetes connection failed: {error}")


# Display retrieved pods
pods = st.session_state.get("pods", [])

if pods:

    st.subheader("Pod Overview")

    st.dataframe(
        pods,
        use_container_width=True
    )

    pod_names = [
        pod["name"] for pod in pods
    ]

    selected_pod = st.selectbox(
        "Select a Pod to Investigate",
        pod_names
    )

    st.divider()

    # Incident investigation
    st.subheader("AI Incident Investigation")

    if st.button("Investigate Selected Pod", type="primary"):

        try:
            with st.spinner(
                "Collecting Kubernetes evidence..."
            ):

                kube_service = KubernetesService()

                evidence = kube_service.investigate_pod(
                    namespace=st.session_state["namespace"],
                    pod_name=selected_pod
                )

            if "error" in evidence:
                st.error(evidence["error"])

            else:
                st.success("Kubernetes evidence collected.")

                with st.expander("Pod Details"):
                    st.json(evidence["pod_details"])

                with st.expander("Container Logs"):
                    st.code(evidence["logs"])

                with st.expander("Kubernetes Events"):
                    st.json(evidence["events"])

                with st.spinner(
                    "Qwen AI is analyzing the incident..."
                ):

                    investigator = IncidentInvestigator()

                    report = investigator.investigate(evidence)

                st.divider()

                st.subheader("AI Investigation Report")

                st.markdown(report)

        except Exception as error:
            st.error(f"Investigation failed: {error}")

else:
    st.info(
        "Enter a namespace and click Load Pods "
        "to begin investigating."
    )
