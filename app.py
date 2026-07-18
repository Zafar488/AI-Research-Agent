"""
app.py
======
Command-line entry point for the AI Research Agent.

Usage:
    python app.py
    python app.py --topic "Agentic AI"
    python app.py --multi
    python app.py --topic "AI" --no-json
"""

from __future__ import annotations

import argparse
import sys

import config
from agent.research_agent import ResearchAgent, ResearchAgentError
from config import ConfigError, load_settings
from utils.helper import Color, Spinner, colored
from utils.logger import get_logger

logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AI Research Agent - search the web, summarize with an LLM, "
        "and generate a structured research report."
    )
    parser.add_argument("--topic", "-t", type=str, default=None,
        help="Research topic to investigate. If omitted, you'll be prompted.")
    parser.add_argument("--multi", "-m", action="store_true",
        help="Research multiple topics in a single run (comma-separated when prompted).")
    parser.add_argument("--no-json", action="store_true",
        help="Skip saving the structured JSON export.")
    return parser.parse_args()


def print_banner() -> None:
    print(colored("=" * 60, Color.CYAN))
    print(colored("        AI RESEARCH AGENT - Live Web Research Tool", Color.BOLD))
    print(colored("=" * 60, Color.CYAN))


def run_single_topic(agent: ResearchAgent, topic: str, save_json: bool) -> None:
    print(f"\n{colored('Researching:', Color.YELLOW)} {topic}\n")

    try:
        with Spinner(f"Searching the web for '{topic}'..."):
            result = agent.run(topic, save_json=save_json)
    except ResearchAgentError as exc:
        print(colored(f"\n[ERROR] {exc}\n", Color.RED))
        logger.error("Research run failed for '%s': %s", topic, exc)
        return
    except Exception as exc:
        print(colored(f"\n[UNEXPECTED ERROR] {exc}\n", Color.RED))
        logger.exception("Unexpected error researching '%s'", topic)
        return

    print(colored("Search Results:", Color.GREEN))
    for i, source in enumerate(result.sources, start=1):
        print(f"  {i}. {source.title}\n     {colored(source.url, Color.CYAN)}")

    print(f"\n{colored('Research Summary:', Color.GREEN)}\n")
    print(result.report_body)

    print(colored("\nSaved files:", Color.GREEN))
    print(f"  - {result.text_path}")
    print(f"  - {result.markdown_path}")
    if result.json_path:
        print(f"  - {result.json_path}")
    print()


def main() -> None:
    args = parse_args()
    print_banner()

    try:
        config.settings = load_settings()
    except ConfigError as exc:
        print(colored(f"\n[CONFIGURATION ERROR]\n{exc}\n", Color.RED))
        print(
            "Fix: copy '.env.example' to '.env' and fill in your API keys, "
            "then run this program again."
        )
        sys.exit(1)

    agent = ResearchAgent()
    save_json = not args.no_json

    if args.multi:
        raw = input(
            "\nEnter research topics, separated by commas "
            "(e.g. 'Agentic AI, Climate Change'):\n> "
        )
        topics = [t.strip() for t in raw.split(",") if t.strip()]
        if not topics:
            print(colored("No valid topics entered. Exiting.", Color.RED))
            sys.exit(1)
        for topic in topics:
            run_single_topic(agent, topic, save_json)
        return

    topic = args.topic
    if not topic:
        topic = input("\nEnter a research topic:\n> ")

    run_single_topic(agent, topic, save_json)


if __name__ == "__main__":
    main()
