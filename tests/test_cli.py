import pytest

from informed_search.cli import main


@pytest.mark.parametrize(
    "argv",
    [
        ["queens"],
        ["queens", "--instance", "csplib-block-10-30-1", "--seed", "3", "--heuristic", "h3"],
        ["queens", "--instance", "csplib-block-10-40-2", "--seed", "2", "--greedy", "--heuristic", "h1"],
        ["seating", "--size", "small", "--solver", "both"],
        ["seating", "--size", "medium", "--noise", "0.3", "--seed", "2"],
        ["killer", "--level", "easy"],
        ["killer", "--level", "medium", "--method", "fc-mrv"],
        ["torso"],
        ["torso", "--instance", "easy", "--method", "tabu", "--evaluations", "40"],
    ],
)
def test_commands_succeed(argv, capsys):
    assert main(argv) == 0
    assert capsys.readouterr().out


def test_unknown_queens_instance_is_an_argument_error(capsys):
    with pytest.raises(SystemExit):
        main(["queens", "--instance", "no-such-board"])

    assert "argument --instance" in capsys.readouterr().err


def test_seating_writes_dimacs_and_reads_an_instance_file(tmp_path, capsys):
    from informed_search import sat, seating

    instance = tmp_path / "tiny.txt"
    instance.write_text(seating.to_text(seating.generate_size("tiny")), encoding="utf-8")
    dimacs = tmp_path / "tiny.cnf"

    assert main(["seating", "--instance", str(instance), "--dimacs", str(dimacs)]) == 0
    cnf = sat.parse_dimacs(dimacs.read_text(encoding="utf-8"))
    assert len(cnf.clauses) == len(seating.encode(seating.generate_size("tiny")).cnf.clauses)


def test_torso_writes_a_submission_that_scores_like_the_printout(tmp_path, capsys):
    import json

    from informed_search import torso

    path = tmp_path / "easy.json"
    assert (
        main(
            [
                "torso",
                "--instance",
                "easy",
                "--method",
                "hc",
                "--evaluations",
                "20",
                "--submission",
                str(path),
            ]
        )
        == 0
    )
    entry = json.loads(path.read_text(encoding="utf-8"))[0]
    assert entry["problem"] == "small-graph"
    assert entry["challenge"] == "spoc-3-torso-decompositions"
    score = torso.evaluate_submission(torso.load("easy"), entry["decisionVector"])
    assert f"-{score:,}" in capsys.readouterr().out
