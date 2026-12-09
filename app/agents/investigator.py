from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL"),
    temperature=0
)

prompt = ChatPromptTemplate.from_messages([
    ("system", """
    You are an experienced DevOps and Kubernetes SRE engineer.
    Investigate incidents, identify probable root causes,
    explain supporting evidence, and suggest actionable fixes.
    Never claim certainty without sufficient evidence.
    """),
    ("human", "{incident}")
])

investigation_chain = prompt | llm


def investigate_incident(incident: str) -> str:
    response = investigation_chain.invoke({
        "incident": incident
    })

    return response.content