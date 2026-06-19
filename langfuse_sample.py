import os
import re
from datetime import datetime
from pathlib import Path

from langfuse import Langfuse


def load_dotenv(dotenv_path: str = ".env") -> None:
    """Load environment variables from a .env file if they are not already set."""
    path = Path(dotenv_path)
    if not path.exists():
        return

    with path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def main() -> None:
    load_dotenv()

    print("Initializing Langfuse client from environment...")
    langfuse = Langfuse()
    print("Langfuse client initialized.")

    with langfuse.start_as_current_observation(
        name="sample-test-span",
        as_type="span",
        metadata={"sample": "langfuse logging"},
        status_message="Starting the test span",
    ) as span:
        print("Started span observation.")
        span.update(output={"status": "span active"}, metadata={"step": "start"})

        with langfuse.start_as_current_observation(
            name="sample-generation",
            as_type="generation",
            model="gpt-4",
            input={"question": "What is Langfuse?"},
            metadata={"sample": "nested generation"},
            status_message="Recording a nested generation observation",
            completion_start_time=datetime.utcnow(),
        ) as generation:
            print("Started nested generation observation.")
            generation.update(
                output="Langfuse is an observability platform for LLM applications.",
                metadata={"result": "ok"},
            )

        span.update(output={"status": "span complete"}, metadata={"step": "end"})

    print("Langfuse logging sample completed.")


if __name__ == "__main__":
    main()
