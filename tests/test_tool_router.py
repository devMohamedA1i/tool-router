from agent_tool_router import ToolRouter, ToolSpec
from agent_tool_router.cli import main


def router():
    r = ToolRouter()
    r.register(ToolSpec("web_search", "Search the web", ("search", "web"), ("query",)))
    r.register(ToolSpec("read_file", "Read a file", ("read",), ("path",)))
    r.register(ToolSpec("send_email", "Send mail", ("email",), ("to", "body")))
    return r


def test_route_by_intent():
    scored = router().route("please search the web for news", top_k=2, available_args={"query"})
    assert scored[0].tool.name == "web_search"


def test_missing_args_penalised():
    scored = {s.tool.name: s for s in router().route("send email", top_k=3, available_args=set())}
    assert scored["send_email"].score < 5


def test_group_filter():
    r = ToolRouter([ToolSpec("a", "alpha", groups=("g1",)), ToolSpec("b", "beta", groups=("g2",))])
    assert [s.tool.name for s in r.route("alpha beta", group="g2")] == ["b"]


def test_cli(capsys):
    assert main(["search the web", "--arg", "query", "--json"]) == 0
    assert "web_search" in capsys.readouterr().out
