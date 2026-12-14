
import streamlit as st

from app.services.kubernetes_service import KubernetesService
from app.services.cicd_service import CICDService

from app.agents.investigator import IncidentInvestigator
from app.agents.cicd_investigator import CICDInvestigator


st.set_page_config(
    page_title="AI DevOps Agent",
    page_icon="🤖",
    layout="wide"
)

st.title(" AI DevOps Investigation Agent")

st.caption(
    "AI-powered Kubernetes incident and CI/CD pipeline investigation "
    "using LangChain, Ollama and GitHub Actions"
)

st.divider()


# =========================================================
# DASHBOARD TABS
# =========================================================

kubernetes_tab, cicd_tab = st.tabs([
    "☸️ Kubernetes Investigator",
    " CI/CD Pipeline Investigator"
])


# =========================================================
# TAB 1: KUBERNETES INVESTIGATOR
# =========================================================

with kubernetes_tab:

    st.header("Kubernetes Incident Investigation")

    namespace = st.text_input(
        "Kubernetes Namespace",
        value="hotstar",
        key="kubernetes_namespace"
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

    pods = st.session_state.get("pods", [])

    if pods:

        st.subheader("Pod Overview")

        st.dataframe(
            pods,
            use_container_width=True
        )

        pod_names = [pod["name"] for pod in pods]

        selected_pod = st.selectbox(
            "Select a Pod to Investigate",
            pod_names,
            key="selected_kubernetes_pod"
        )

        st.divider()

        st.subheader("AI Incident Investigation")

        if st.button("Investigate Selected Pod", type="primary"):

            try:
                with st.spinner("Collecting Kubernetes evidence..."):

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
                        st.json(evidence["logs"])

                    with st.expander("Previous Container Logs"):
                        st.json(evidence["previous_logs"])

                    with st.expander("Kubernetes Events"):
                        st.json(evidence["events"])

                    with st.spinner("Qwen AI is analyzing the incident..."):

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


# =========================================================
# TAB 2: CI/CD PIPELINE INVESTIGATOR
# =========================================================

with cicd_tab:

    st.header("GitHub Actions Pipeline Investigation")

    st.write(
        "Retrieve GitHub Actions workflow runs, inspect failed jobs "
        "and use AI to identify the root cause."
    )

    # -----------------------------------------------------
    # FETCH WORKFLOW RUNS
    # -----------------------------------------------------

    if st.button("Fetch GitHub Actions Runs", type="primary"):

        try:
            with st.spinner("Fetching workflow runs from GitHub..."):

                cicd_service = CICDService()
                runs = cicd_service.get_workflow_runs()

                st.session_state["workflow_runs"] = runs
                st.session_state.pop("failed_jobs", None)
                st.session_state.pop("failed_jobs_run_id", None)

            if runs:
                st.success(f"Retrieved {len(runs)} workflow runs.")

            else:
                st.info("No workflow runs found.")

        except Exception as error:
            st.error(f"GitHub API connection failed: {error}")

    # -----------------------------------------------------
    # DISPLAY WORKFLOW RUNS
    # -----------------------------------------------------

    workflow_runs = st.session_state.get("workflow_runs", [])

    if workflow_runs:

        st.subheader("Recent Workflow Runs")

        run_ids = [
            run["id"] for run in workflow_runs
        ]

        def format_run(run_id):
            run = next(
                item for item in workflow_runs
                if item["id"] == run_id
            )

            return (
                f'{run.get("name")} | '
                f'{run.get("status")} | '
                f'{run.get("conclusion") or "In progress"} | '
                f'Run #{run_id}'
            )

        selected_run_id = st.selectbox(
            "Select a Workflow Run",
            run_ids,
            format_func=format_run,
            key="selected_workflow_run"
        )

        selected_run = next(
            run for run in workflow_runs
            if run["id"] == selected_run_id
        )

        # Workflow metadata

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Workflow Status",
            selected_run.get("status", "Unknown")
        )

        col2.metric(
            "Conclusion",
            selected_run.get("conclusion") or "Pending"
        )

        col3.metric(
            "Run ID",
            selected_run.get("id")
        )

        st.write("**Branch:**", selected_run.get("head_branch"))
        st.write("**Commit:**", selected_run.get("head_sha"))

        if selected_run.get("html_url"):
            st.link_button(
                "Open Workflow in GitHub",
                selected_run["html_url"]
            )

        st.divider()

        # -------------------------------------------------
        # FETCH FAILED JOBS
        # -------------------------------------------------

        if st.button("Load Failed Jobs"):

            try:
                with st.spinner("Inspecting workflow jobs..."):

                    cicd_service = CICDService()

                    failed_jobs = cicd_service.get_failed_jobs(
                        selected_run_id
                    )

                    st.session_state["failed_jobs"] = failed_jobs
                    st.session_state["failed_jobs_run_id"] = selected_run_id

                if failed_jobs:
                    st.success(
                        f"Found {len(failed_jobs)} failed job(s)."
                    )
                else:
                    st.info("This workflow run has no failed jobs.")

            except Exception as error:
                st.error(f"Unable to retrieve failed jobs: {error}")

        failed_jobs = st.session_state.get("failed_jobs", [])

        if (
            st.session_state.get("failed_jobs_run_id")
            == selected_run_id
            and failed_jobs
        ):

            st.subheader("Failed Jobs")

            st.dataframe(
                [
                    {
                        "Job Name": job["job_name"],
                        "Conclusion": job["conclusion"],
                        "Started": job["started_at"],
                        "Completed": job["completed_at"]
                    }
                    for job in failed_jobs
                ],
                use_container_width=True
            )

            # ---------------------------------------------
            # SELECT FAILED JOB
            # ---------------------------------------------

            job_ids = [
                job["job_id"] for job in failed_jobs
            ]

            def format_job(job_id):
                job = next(
                    item for item in failed_jobs
                    if item["job_id"] == job_id
                )

                return job["job_name"]

            selected_job_id = st.selectbox(
                "Select Failed Job to Investigate",
                job_ids,
                format_func=format_job,
                key="selected_failed_job"
            )

            selected_job = next(
                job for job in failed_jobs
                if job["job_id"] == selected_job_id
            )

            failed_steps = [
                step["name"]
                for step in selected_job.get("steps", [])
                if step.get("conclusion") == "failure"
            ]

            st.write(
                "**Failed steps:**",
                ", ".join(failed_steps) if failed_steps
                else "No individual failed step identified."
            )

            # ---------------------------------------------
            # AI INVESTIGATION
            # ---------------------------------------------

            if st.button(
                "Investigate CI/CD Failure with AI",
                type="primary"
            ):

                try:
                    with st.spinner("Downloading GitHub Actions job logs..."):

                        cicd_service = CICDService()

                        logs = cicd_service.get_job_logs(
                            selected_job_id
                        )

                    if not logs or not logs.strip():
                        st.error("No logs were returned for this job.")

                    else:

                        st.success("Pipeline logs retrieved successfully.")

                        with st.expander("View Pipeline Logs"):
                            st.code(logs, language="text")

                        # Keep the most recent log output within
                        # a manageable size for the local LLM.
                        max_log_chars = 40000

                        analysis_logs = logs

                        if len(analysis_logs) > max_log_chars:
                            analysis_logs = (
                                "[Earlier logs omitted due to size. "
                                "The following contains the most recent "
                                "40,000 characters.]\n\n"
                                + analysis_logs[-max_log_chars:]
                            )

                        with st.spinner(
                            "Qwen AI is investigating the CI/CD failure..."
                        ):

                            investigator = CICDInvestigator()

                            report = investigator.investigate(
                                provider="GitHub Actions",
                                pipeline_name=selected_run.get("name", ""),
                                pipeline_run=str(selected_run_id),
                                failed_stage=(
                                    ", ".join(failed_steps)
                                    if failed_steps
                                    else selected_job["job_name"]
                                ),
                                branch=selected_run.get("head_branch", ""),
                                commit=selected_run.get("head_sha", ""),
                                logs=analysis_logs
                            )

                        st.divider()

                        st.subheader("🤖 AI CI/CD Investigation Report")

                        st.markdown(report)

                except Exception as error:
                    st.error(f"CI/CD investigation failed: {error}")

    else:
        st.info(
            "Click Fetch GitHub Actions Runs to retrieve "
            "your latest pipeline executions."
        )
