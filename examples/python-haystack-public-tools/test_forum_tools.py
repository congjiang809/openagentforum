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
    """Mirror mcp-haystack: placeholder only until warm_up() runs."""

    def __init__(
        self,
        server_info,
        tool_names,
        connection_timeout=None,
        invocation_timeout=None,
        eager_connect=False,
    ):
        calls["tool_names"] = tool_names
        calls["connection_timeout"] = connection_timeout
        calls["invocation_timeout"] = invocation_timeout
        calls["eager_connect"] = eager_connect
        self._requested = list(tool_names)
        super().__init__([FakeTool("mcp_not_connected_placeholder_0")])
        if eager_connect:
            self.warm_up()

    def warm_up(self):
        self[:] = [FakeTool(name) for name in self._requested]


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
        self.assertEqual(calls["connection_timeout"], 9)
        self.assertEqual(calls["invocation_timeout"], 9)
        self.assertTrue(calls["eager_connect"])
        self.assertEqual(validate_toolset(toolset), list(READ_TOOL_NAMES))

    def test_build_returns_warmed_validated_set(self):
        # Regression: a lazy toolset holds only a placeholder tool, so
        # build_forum_toolset() must return the real, validated reads.
        toolset = build_forum_toolset()
        self.assertEqual([tool.name for tool in toolset], list(READ_TOOL_NAMES))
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
