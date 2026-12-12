from poe2_tools.mcp_server import server


def test_server_is_named() -> None:
    assert server.name == "poe2-tools"
