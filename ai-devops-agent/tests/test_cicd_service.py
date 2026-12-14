
from app.services.cicd_service import CICDService


def main():

    print("\nConnecting to GitHub Actions...\n")

    service = CICDService()

    try:
        runs = service.get_workflow_runs()

        if not runs:
            print("No workflow runs found.")
            return

        print(f"Found {len(runs)} workflow runs.\n")

        for run in runs:

            print("-" * 60)

            print("Workflow:", run.get("name"))
            print("Run ID:", run.get("id"))
            print("Branch:", run.get("head_branch"))
            print("Status:", run.get("status"))
            print("Conclusion:", run.get("conclusion"))
            print("Commit:", run.get("head_sha"))
            print("URL:", run.get("html_url"))

            if run.get("conclusion") == "failure":

                print("\nFAILED JOBS:")

                failed_jobs = service.get_failed_jobs(
                    run.get("id")
                )

                for job in failed_jobs:

                    print("\nJob:", job["job_name"])
                    print("Conclusion:", job["conclusion"])

                    for step in job["steps"]:
                        if step.get("conclusion") == "failure":
                            print("Failed step:", step["name"])

        print("\nGitHub Actions integration successful!")

    except Exception as error:

        print("\nGitHub API Error:", error)


if __name__ == "__main__":
    main()
