"""CLI entry point for the LangGraph-based agentic Engineering Operations solution."""
import logging
import os

from dotenv import load_dotenv
from agentic_workflow import run_agentic_review

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

if __name__ == "__main__":
    logging.getLogger("engineering_ops").info(
        "Starting Engineering Operations Agent; execution_mode=manual_cli"
    )
    result = run_agentic_review(
        service=os.getenv("SERVICE_NAME", "policy-api"),
        environment=os.getenv("ENVIRONMENT", "production"),
        lookback_hours=int(os.getenv("LOOKBACK_HOURS", "24")),
        max_rounds=int(os.getenv("AGENT_MAX_ROUNDS", "3")),
    )
    print(result["report"])
    print(f"\\nSaved report: {result['report_path']}")
