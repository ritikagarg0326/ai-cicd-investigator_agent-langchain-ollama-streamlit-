
import os
import io
import zipfile

import truststore

# Use the Windows certificate store for HTTPS verification.
truststore.inject_into_ssl()

import requests
from dotenv import load_dotenv

load_dotenv()


class CICDService:

    def __init__(self):

        self.github_token = os.getenv("GITHUB_TOKEN")
        self.github_owner = os.getenv("GITHUB_OWNER")
        self.github_repo = os.getenv("GITHUB_REPO")

        if not self.github_owner or not self.github_repo:
            raise ValueError(
                "GITHUB_OWNER and GITHUB_REPO must be configured in .env"
            )

        self.base_url = (
            f"https://api.github.com/repos/"
            f"{self.github_owner}/{self.github_repo}"
        )

        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        if self.github_token:
            self.headers["Authorization"] = (
                f"Bearer {self.github_token}"
            )

        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_workflow_runs(self):

        response = self.session.get(
            f"{self.base_url}/actions/runs",
            params={"per_page": 20},
            timeout=30
        )

        response.raise_for_status()

        return response.json().get("workflow_runs", [])

    def get_workflow_jobs(self, run_id):

        response = self.session.get(
            f"{self.base_url}/actions/runs/{run_id}/jobs",
            timeout=30
        )

        response.raise_for_status()

        return response.json().get("jobs", [])

    def get_failed_jobs(self, run_id):

        jobs = self.get_workflow_jobs(run_id)

        failed_jobs = []

        for job in jobs:

            if job.get("conclusion") == "failure":

                failed_jobs.append({
                    "job_id": job.get("id"),
                    "job_name": job.get("name"),
                    "status": job.get("status"),
                    "conclusion": job.get("conclusion"),
                    "started_at": job.get("started_at"),
                    "completed_at": job.get("completed_at"),
                    "steps": job.get("steps", [])
                })

        return failed_jobs

    def get_job_logs(self, job_id):

        response = self.session.get(
            f"{self.base_url}/actions/jobs/{job_id}/logs",
            timeout=60,
            allow_redirects=True
        )

        response.raise_for_status()

        # GitHub may return a ZIP archive containing job logs.
        if zipfile.is_zipfile(io.BytesIO(response.content)):

            log_contents = []

            with zipfile.ZipFile(
                io.BytesIO(response.content)
            ) as archive:

                for filename in archive.namelist():

                    if filename.lower().endswith(".txt"):

                        content = archive.read(filename).decode(
                            "utf-8",
                            errors="replace"
                        )

                        log_contents.append(
                            f"\n{'=' * 70}\n"
                            f"LOG FILE: {filename}\n"
                            f"{'=' * 70}\n"
                            f"{content}"
                        )

            if not log_contents:
                raise RuntimeError(
                    "The downloaded ZIP archive contains no text logs."
                )

            return "\n".join(log_contents)

        # Fallback if GitHub returns plain text.
        return response.text
