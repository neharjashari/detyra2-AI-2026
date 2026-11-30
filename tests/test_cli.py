import pytest

from informed_search.cli import main


@pytest.mark.parametrize(
    "argv",
    [
        ["queens"],
        ["queens", "--instance", "csplib-block-10-30-1", "--seed", "3", "--heuristic", "h3"],
        ["queens", "--instance", "csplib-block-10-40-2", "--seed", "2", "--greedy", "--heuristic", "h1"],
    ],
)
def test_commands_succeed(argv, capsys):
    assert main(argv) == 0
    assert capsys.readouterr().out


def test_unknown_queens_instance_is_an_argument_error(capsys):
    with pytest.raises(SystemExit):
        main(["queens", "--instance", "no-such-board"])

    assert "argument --instance" in capsys.readouterr().err
