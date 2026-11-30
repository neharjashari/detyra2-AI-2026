import pytest

from informed_search import sat, seating


def test_generated_full_instance_matches_the_assignment():
    inst = seating.generate_size("full")

    assert len(inst.gender) == 100
    assert (inst.tables, inst.seats, inst.max_difference) == (10, 10, 3)
    assert list(inst.gender.values()).count("m") == 50
    assert len(inst.apart) == 150 and len(set(inst.apart)) == 150
    assert len(inst.together) == 15


def test_instance_text_round_trip():
    inst = seating.generate_size("small", seed=4)

    assert seating.parse(seating.to_text(inst)) == inst


def test_parse_rejects_unknown_guests_and_wrong_guest_count():
    text = seating.to_text(seating.generate_size("tiny"))

    with pytest.raises(ValueError):
        seating.parse(text + "apart M1 M99\n")
    with pytest.raises(ValueError):
        seating.parse(text + "guest M7 f\n")


def test_gender_limit_for_ten_seats():
    # |m - f| <= 3 with m + f = 10 means 4 <= m <= 6
    assert seating.gender_limit(seating.generate_size("full")) == 6


def test_clause_counts_of_the_simple_constraints():
    inst = seating.generate_size("full")
    kinds = seating.encode(inst).cnf.kinds

    assert kinds["1. every guest has a table"] == 100
    assert kinds["2. at most one table per guest"] == 100 * 45
    assert kinds["3. forbidden pairs apart"] == 150 * 10
    assert kinds["4. groups together"] == sum(2 * 10 * (len(g) - 1) for g in inst.together)


@pytest.mark.parametrize("size", ["tiny", "small", "medium"])
def test_walksat_seating_respects_the_original_rules(size):
    inst = seating.generate_size(size)
    enc = seating.encode(inst)
    result = sat.walksat(enc.cnf, noise=0.2, max_flips=500_000, seed=1)

    assert result.status == "solved"
    assert seating.violations(inst, seating.decode(inst, enc, result.assignment)) == []


def test_gsat_solves_the_tiny_instance():
    inst = seating.generate_size("tiny")
    enc = seating.encode(inst)
    result = sat.gsat(enc.cnf, max_flips=1_000, max_tries=20, seed=1)

    assert result.status == "solved"
    assert seating.violations(inst, seating.decode(inst, enc, result.assignment)) == []


def test_violations_finds_broken_rules():
    inst = seating.Instance(
        2, 2, 0, {"M1": "m", "M2": "m", "M3": "f", "M4": "f"}, [("M1", "M3")], [["M2", "M4"]]
    )
    good = {"M1": 0, "M4": 0, "M2": 1, "M3": 1}
    apart_broken = {"M1": 0, "M3": 0, "M2": 1, "M4": 1}
    men_together = {"M1": 0, "M2": 0, "M3": 1, "M4": 1}

    assert seating.violations(inst, good) == ["group M2 M4 is split"]
    assert seating.violations(inst, apart_broken) == ["M1 and M3 share table 1"]
    assert "table 1 has 2 men and 0 women" in seating.violations(inst, men_together)
