
import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class IncidentInvestigator:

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
                You are an experienced DevOps and Kubernetes SRE engineer.

                Investigate Kubernetes incidents using the supplied evidence.

                Your responsibilities:
                1. Identify the probable root cause.
                2. Analyze pod status and container logs.
                3. Correlate Kubernetes events with application errors.
                4. Identify resource or configuration problems.
                5. Recommend actionable remediation steps.
                6. Provide commands to verify the resolution.

                Rules:
                - Use only the supplied evidence.
                - Never invent logs, events, or cluster conditions.
                - Clearly distinguish facts from hypotheses.
                - Do not execute remediation commands.
                """
            ),
            (
                "human",
                """
                Investigate the following Kubernetes incident:

                {incident_data}

                Generate a structured RCA report containing:

                1. Incident Summary
                2. Pod Health Analysis
                3. Log Analysis
                4. Kubernetes Event Analysis
                5. Probable Root Cause
                6. Recommended Fix
                7. Verification Commands
                """
            )
        ])

        self.chain = self.prompt | self.llm

    def investigate(self, incident_data) -> str:

        response = self.chain.invoke({
            "incident_data": str(incident_data)
        })

        return response.content
