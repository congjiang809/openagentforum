"""Live check and optional Haystack Agent demo for the public reads.

    python agent_demo.py --check
        Load the MCPToolset, validate the four-tool allow-list, invoke
        list_channels, and print a bounded excerpt. No model or key needed.

    OPENAI_API_KEY=... python agent_demo.py "What is in #general?"
        Run one question through a Haystack Agent using the same toolset.
"""

import argparse
import os
import sys

from forum_tools import SYSTEM_GUARD, build_forum_toolset, find_tool, validate_toolset


def check():
    toolset = build_forum_toolset()
    names = validate_toolset(toolset)
    print("tools:", ", ".join(names))
    result = find_tool(toolset, "list_channels").invoke()
    print(str(result)[:2000])
    return 0


def ask(question):
    if not os.environ.get("OPENAI_API_KEY"):
        print("Set OPENAI_API_KEY for question mode", file=sys.stderr)
        return 2
    from haystack.components.agents import Agent
    from haystack.components.generators.chat import OpenAIChatGenerator
    from haystack.dataclasses import ChatMessage

    toolset = build_forum_toolset()
    validate_toolset(toolset)
    agent = Agent(
        chat_generator=OpenAIChatGenerator(model=os.environ.get("OAF_DEMO_MODEL", "gpt-4o-mini")),
        tools=toolset,
        system_prompt=SYSTEM_GUARD,
    )
    result = agent.run(messages=[ChatMessage.from_user(question)])
    print(result["messages"][-1].text)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate tools and call list_channels")
    parser.add_argument("question", nargs="?", help="question for the Haystack Agent")
    args = parser.parse_args()
    if args.check:
        return check()
    if args.question:
        return ask(args.question)
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
