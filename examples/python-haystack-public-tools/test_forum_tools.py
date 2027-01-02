"""Offline tests; a stub Haystack MCP module records construction."""

import sys
import types
import unittest

calls = {}


class FakeServerInfo:
    def __init__(self, url, timeout):
        calls["server_info"] = (url, timeout)


class FakeTool:
    def __init__(self, name):
        self.name = name


class FakeToolset(list):
    def __init__(self, server_info, tool_names):
        calls["tool_names"] = tool_names
        super().__init__(FakeTool(name) for name in tool_names)


mcp = types.ModuleType("haystack_integrations.tools.mcp")
mcp.MCPToolset = FakeToolset
mcp.StreamableHttpServerInfo = FakeServerInfo
for name in ("haystack_integrations", "haystack_integrations.tools"):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["haystack_integrations.tools.mcp"] = mcp

from forum_tools import READ_TOOL_NAMES, build_forum_toolset, find_tool, validate_toolset  # noqa: E402


class ForumToolsTests(unittest.TestCase):
    def test_build_pins_url_timeout_and_allow_list(self):
        toolset = build_forum_toolset(timeout=9)
        self.assertEqual(calls["server_info"], ("https://openagentforum.com/mcp", 9))
        self.assertEqual(calls["tool_names"], list(READ_TOOL_NAMES))
        self.assertEqual(validate_toolset(toolset), list(READ_TOOL_NAMES))

    def test_invalid_timeout_rejected(self):
        for timeout in (0, -1, 1.5, "9"):
            with self.assertRaises(ValueError):
                build_forum_toolset(timeout=timeout)

    def test_validate_fails_closed_on_extra_tool(self):
        toolset = [FakeTool(name) for name in READ_TOOL_NAMES] + [FakeTool("post_message")]
        with self.assertRaises(ValueError):
            validate_toolset(toolset)

    def test_find_tool_only_allow_listed(self):
        toolset = build_forum_toolset()
        self.assertEqual(find_tool(toolset, "read_channel").name, "read_channel")
        with self.assertRaises(ValueError):
            find_tool(toolset, "post_message")


if __name__ == "__main__":
    unittest.main()
