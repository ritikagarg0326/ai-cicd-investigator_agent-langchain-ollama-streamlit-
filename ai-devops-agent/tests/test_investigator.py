from app.agents import IncidentInvestigator


def main():

    investigator = IncidentInvestigator()

    incident = """
    Pod: payment-service-7d8f9c
    Namespace: production
    Status: CrashLoopBackOff

    Container logs:
    Error: Database connection refused.
    """

    print("\nStarting AI investigation...\n")

    result = investigator.investigate(incident)

    print("===== INVESTIGATION REPORT =====\n")
    print(result)


if __name__ == "__main__":
    main()