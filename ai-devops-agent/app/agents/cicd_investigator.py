
import os
from dotenv import load_dotenv

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()


class CICDInvestigator:

    def __init__(self):

        model_name = os.getenv("OLLAMA_MODEL")

        if not model_name:
            raise ValueError("OLLAMA_MODEL is missing in .env")

        self.llm = ChatOllama(
            model=model_name,
            temperature=0
        )

        self.prompt = ChatPromptTemplate.from_messages([

            (
                "system",
                """
                You are a Senior DevOps Engineer and CI/CD Pipeline
                Troubleshooting Specialist.

                Your responsibility is to investigate failed CI/CD
                pipelines and identify their probable root causes.

                You have expertise in:

                - Jenkins pipelines
                - GitHub Actions
                - GitLab CI/CD
                - Docker builds
                - Kubernetes deployments
                - Terraform execution
                - AWS deployment pipelines
                - Linux shell scripts
                - Build and dependency failures
                - Test execution failures
                - Deployment and infrastructure failures

                INVESTIGATION RULES:

                1. Analyze the complete pipeline logs.
                2. Identify the exact failing stage or step when possible.
                3. Extract important error messages.
                4. Differentiate the actual root cause from secondary errors.
                5. Identify whether the failure is related to:
                   - Source code
                   - Dependencies
                   - Build configuration
                   - Docker
                   - Infrastructure
                   - Authentication
                   - Network connectivity
                   - Testing
                   - Deployment
                6. Recommend practical remediation steps.
                7. Provide commands or configuration examples to verify fixes.
                8. Never invent log entries or pipeline stages.
                9. Clearly distinguish confirmed evidence from hypotheses.
                10. Never expose or reproduce secrets found in logs.
                11. Never claim that a fix has been executed.

                Your response must be technically accurate and actionable.
                """
            ),

            (
                "human",
                """
                Investigate the following CI/CD pipeline failure.

                CI/CD PROVIDER:
                {provider}

                PIPELINE NAME:
                {pipeline_name}

                PIPELINE RUN:
                {pipeline_run}

                FAILED STAGE:
                {failed_stage}

                BRANCH:
                {branch}

                COMMIT:
                {commit}

                PIPELINE LOGS:
                {logs}

                Generate a detailed investigation report using
                the following structure:

                1. Incident Summary
                2. Pipeline Failure Analysis
                3. Failed Stage Identification
                4. Error Log Analysis
                5. Probable Root Cause
                6. Supporting Evidence
                7. Recommended Fix
                8. Verification Steps
                9. Prevention Recommendations

                If information is missing, explicitly mention it.
                Do not assume that an unprovided stage or command failed.
                """
            )

        ])

        self.chain = self.prompt | self.llm

    def investigate(
        self,
        provider,
        pipeline_name,
        pipeline_run,
        failed_stage,
        branch,
        commit,
        logs
    ):

        response = self.chain.invoke({

            "provider": provider,
            "pipeline_name": pipeline_name,
            "pipeline_run": pipeline_run,
            "failed_stage": failed_stage,
            "branch": branch,
            "commit": commit,
            "logs": logs

        })

        return response.content
