"""Tests for claude/statusline.py.

The helpers are checked against known answers. The layout is checked by the
rules it has to keep at every size: each line fits the width Claude Code gives
it, the divider lands in one column, a box is never cut open, and the grids line
up.
"""

import json
import os
import re
import subprocess
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "claude"))
import statusline as sl  # noqa: E402

NOW = 1_800_000_000
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def plain(text):
    return ANSI.sub("", text)


def state(**kw):
    st = SimpleNamespace(
        model="Opus 5.5", effort="High", lvl="high", now=NOW,
        ctx_tok=191_093, win=1_000_000, ac_pct=39, win_pct=19,
        five_pct=2, seven_pct=92, fable_pct=100,
        five_r="4h46m", seven_r="2d21h", fable_r="2d21h",
        cpu_pct=10, cores=[30, 20, 10, 5, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8], ncpu=14,
        in_git=True, branch="main", ahead=0, behind=7, dirty=2, dir="~/git/personal/bluebird", repo="bluebird", repo_k=0,
        kube="admin@stable", ns="default", sid8="1feba53f", cost="3.63", turns=220, sname="claude-00",
        five_pace=111, seven_pace=164, fable_pace=167,
    )
    for k, v in kw.items():
        setattr(st, k, v)
    return st


# The states the layout has to hold up in: every value past its limit, a long
# branch and session name, outside a repo, and each optional part missing.
STATES = {
    "typical": state(),
    "all boxed": state(ac_pct=120, win_pct=95, five_pct=88, seven_pct=100, cpu_pct=99,
                       cost="140.00", turns=400, five_pace=160, seven_pace=190, fable_pace=200, cores=[100] * 14),
    "long names": state(branch="feat/a-very-long-branch-name-that-keeps-going", sname="a-session-name-that-runs-long",
                        dir="~/claude-scratch/claude-501/-Users-tj--claude/1feba53f/scratchpad",
                        kube="arn:aws:eks:us-west-2:cluster/x"),
    "no git": state(in_git=False, dir="/"),
    "no fable": state(fable_pct=None),
    "no pace yet": state(five_pace=None, seven_pace=None, fable_pace=None),
    "no cores": state(cores=[]),
    "no namespace": state(kube="", ns=""),
    "8 cores": state(ncpu=8, cores=[50, 40, 30, 20, 10, 0, 90, 80]),
}

SIZES = list(range(60, 221, 7))


def rows(st, cols, lines=0):
    return [plain(r) for r in sl.render(st, cols, lines).split("\n")]


# --- Layout ---
@pytest.mark.parametrize("name", STATES)
@pytest.mark.parametrize("cols", SIZES)
def test_every_line_fits(name, cols):
    for r in rows(STATES[name], cols):
        assert len(r) <= cols - 5, r


@pytest.mark.parametrize("name", STATES)
@pytest.mark.parametrize("cols", SIZES)
def test_divider_in_one_column(name, cols):
    at = {r.find(" │ ") for r in rows(STATES[name], cols)}
    assert len(at) == 1


@pytest.mark.parametrize("name", STATES)
@pytest.mark.parametrize("cols", SIZES)
def test_no_box_is_cut_open(name, cols):
    for r in rows(STATES[name], cols):
        assert r.count("▕") == r.count("▏"), r


@pytest.mark.parametrize("name", STATES)
@pytest.mark.parametrize("cols", SIZES)
def test_grids_line_up(name, cols):
    rs = rows(STATES[name], cols)
    top, bottom = rs[0], rs[-1]
    # Two columns of numbers: Compact over the reset times over Turn, and Window over
    # the paces over Cost. Each column's labels and branches start together,
    # and its numbers line up; the paces drop on a narrow terminal.
    trees = [[m.start() for m in re.finditer("[↻𝐏├└]", r)] for r in rs[1:-1]]
    trees = [(r, g) for r, g in zip(rs[1:-1], trees) if g]
    paces = "𝐏" in rs[1]
    for col, (a, b) in enumerate((("Compact:", "Turn:"), ("Window:", "Cost:"))):
        # The narrowest terminal drops the second column.
        if a not in top:
            assert cols <= 60 and b not in bottom
            continue
        heads = [(top, top.index(a)), (bottom, bottom.index(b))]
        if col == 0 or paces:
            heads += [(r, g[col]) for r, g in trees]
        assert len({h for _, h in heads}) == 1, rs
        nums = {next(j for j in range(h + 4, len(r)) if r[j] in "0123456789$–") for r, h in heads}
        assert len(nums) == 1, rs
    if cols >= 140:
        assert paces


@pytest.mark.parametrize("cols", SIZES)
def test_columns_stay_put_whatever_the_rows_show(cols):
    """The columns move with the terminal's width, never with a long session
    name, a big cost or a value past its limit."""
    def marks(st):
        rs = rows(st, cols)
        bars = [r.find(" │ ") for r in rs]
        return (bars, [r.find(lab) for r, lab in ((rs[0], "Compact:"), (rs[0], "Window:"), (rs[4], "Cost:"))],
                [r.rfind(" │ ") for r in rs[1:]])
    want = marks(state())
    for name, st in STATES.items():
        if name != "8 cores":
            assert marks(st) == want, name
    assert marks(state(sname="x" * 60, cost="1529.75", turns=434, dir="~/" + "y" * 80)) == want


@pytest.mark.parametrize("name", STATES)
def test_bars_share_a_width(name):
    # The divider after each bar is the first │ drawn in icy blue.
    edge = sl.DIV + "│"
    # Without Fable its row has no bar.
    ends = {len(plain(r[:r.index(edge)])) for r in sl.render(STATES[name], 160).split("\n") if edge in r}
    assert len(ends) == 1


def test_five_rows_when_the_height_is_unknown():
    assert len(rows(state(), 145)) == 5
    assert len(rows(state(), 145, 0)) == 5


@pytest.mark.parametrize("lines,labels", [
    (40, ["Ctx", "5h", "7d", "Fable", "CPU"]), (30, ["Ctx", "5h", "7d", "Fable", "CPU"]),
    (29, ["Ctx", "5h", "7d", "Fable"]), (24, ["Ctx", "5h", "7d"]), (19, ["Ctx", "5h"]), (14, ["Ctx"]), (3, ["Ctx"]),
])
def test_short_terminal_drops_cpu_then_the_limits(lines, labels):
    rs = rows(state(), 160, lines)
    assert [r.split(":")[0] for r in rs] == labels
    # The numbers and names lose their last rows too.
    assert [re.split(" [│✻] ", r)[-1].split(":")[0] for r in rs] == ["Model", "Name", "Dir", "Git", "K8s"][:len(rs)]
    # Turn and Cost are the numbers' last row, so they go with CPU; Compact and Window stay.
    assert "Compact:" in rs[0] and "Window:" in rs[0]
    assert ("Turn:" in rs[-1] and "Cost:" in rs[-1]) == (labels[-1] == "CPU")
    assert not any("Turn:" in r or "Cost:" in r for r in rs[:-1])


def test_bars_stack_with_cpu_last_and_the_numbers_stay():
    rs = rows(state(), 200)
    assert [r.split(":")[0] for r in rs] == ["Ctx", "5h", "7d", "Fable", "CPU"]
    # Each limit's reset and pace share its bar's row.
    assert "Compact:" in rs[0] and "Window:" in rs[0] and "↻" in rs[1] and re.search("└─+ +2d21h", rs[3])
    assert "Cost:" in rs[4] and "Turn:" in rs[4]
    # Without Fable its place stays blank and CPU stays at the bottom.
    rs = rows(state(fable_pct=None), 200)
    assert rs[3].startswith(" " * 7) and rs[4].startswith("CPU:")


@pytest.mark.parametrize("name", STATES)
@pytest.mark.parametrize("cols", SIZES)
@pytest.mark.parametrize("lines", [29, 24, 19, 14])
def test_short_terminal_keeps_the_rules(name, cols, lines):
    rs = rows(STATES[name], cols, lines)
    assert len({r.find(" │ ") for r in rs}) == 1
    for r in rs:
        assert len(r) <= cols - 5 and r.count("▕") == r.count("▏"), r


def test_trees_end_on_the_last_row_shown():
    rs = rows(state(), 200, 29)
    assert "├" in rs[2] and re.search("└─+ +2d21h", rs[3])
    rs = rows(state(), 200, 24)
    assert re.search("└─+ +2d21h", rs[2]) and "├" not in rs[2]
    assert re.search("↻─+ +4h46m", rows(state(), 200, 19)[1])


def test_top_row_and_five_hour_number_are_bold():
    top = sl.build_left(state(), 24)[sl.ORDER[0]]
    assert all(s.startswith(sl.BOLD) for _, s in top.parts)
    assert "Compact" in top.plain and "Window" in top.plain
    out = sl.render(state(), 200).split("\n")
    assert sl.BOLD + sl.OK + "2%" in out[1]
    # The rest of the 5h row, and the rows below, stay plain.
    assert out[1].startswith(sl.LAB + "5h") and not out[2].startswith(sl.BOLD)
    assert sl.BOLD + sl.LAB + "Cost" not in out[4]


def test_folder_has_its_own_row():
    rs = rows(state(), 160)
    labels = [re.split(" [│✻] ", r)[-1].split(":")[0] for r in rs]
    assert labels == ["Model", "Name", "Dir", "Git", "K8s"]
    assert "Dir:   ~/git/personal/bluebird" in rs[2] and "bluebird" not in rs[3]
    assert rows(state(in_git=False), 160)[3].endswith("Git:   –")
    assert "K8s:   –" in rows(state(kube=""), 160)[4]


def test_details_follow_a_slash():
    rs = rows(state(), 200)
    assert rs[0].endswith(" ✻ Model: Opus 5.5/High")
    assert rs[1].endswith("Name:  1feba53f/claude-00")
    assert rs[4].endswith("K8s:   admin@stable/default")


def test_narrow_terminal_trims_details_before_the_right_side():
    wide, narrow = rows(state(), 200), rows(state(), 120)
    assert "claude-00" in wide[1]
    for r in narrow:
        assert not r.endswith("/") and not r.endswith("/…"), r
    assert "Model:" in narrow[0] and "Dir:" in narrow[2]
    assert "𝐏" in narrow[1] and "Window:" in narrow[0] and "Cost:" in narrow[4] and "Turn:" in narrow[4]


def test_very_narrow_terminal_keeps_only_the_bars():
    rs = rows(state(ncpu=24, cores=[]), 50)
    assert all("Model:" not in r and "Dir:" not in r for r in rs)


def test_number_sits_in_the_middle_of_its_bar():
    r = rows(state(), 160)[1]  # 5h
    bar = r[7:r.index(" │ ")]
    i = bar.index("2%")
    assert abs(i - (len(bar) - i - 2)) <= 3


# --- Helpers ---
@pytest.mark.parametrize("d,want", [
    (None, "-"), (-5, "now"), (59, "0m"), (61, "1m"), (3600, "1h0m"), (3 * 3600 + 7 * 60, "3h7m"),
    (86_399, "23h59m"), (86_400, "1d0h"), (35 * 3600 + 51 * 60, "1d11h"), (3 * 86400 + 5 * 3600, "3d5h"),
])
def test_fmt_reset(d, want):
    assert sl.fmt_reset(0 if d is None else NOW + d, NOW) == want


@pytest.mark.parametrize("lvl", ["low", "medium", "high", "xhigh"])
def test_spark_takes_the_effort_color(lvl):
    assert sl.spark(lvl, NOW).parts == [("✻", sl.E + "[1m" + sl.EFFORT[lvl])]


def test_max_spark_steps_through_the_rainbow():
    colors = {sl.spark("max", NOW + i).parts[0][1] for i in range(len(sl.RAINBOW))}
    assert len(colors) == len(sl.RAINBOW)
    assert sl.spark("other", NOW).parts == [("✻", sl.SLASH)]


def test_long_names_shorten_only_without_room():
    st = STATES["long names"]
    wide = rows(st, 260)
    assert wide[2].endswith("Dir:   " + st.dir)
    assert "Git:   " + st.branch + " ↓7" in wide[3]
    narrow = rows(st, 110)
    assert "Dir:   …" in narrow[2] and narrow[2].endswith("scratchpad")
    assert "Git:   feat/" in narrow[3] and "… ↓7 ✚2" in narrow[3]


@pytest.mark.parametrize("p,repo,k,want", [
    ("~/git/personal/ai-config", "ai-config", 0, "ai-config"),
    ("~/git/personal/ai-config/foobar", "ai-config", 1, "ai-config"),
    ("…/ai-config/foobar", "ai-config", 1, "ai-config"),
    ("…i-config", "ai-config", 0, "…i-config"),      # the repo's folder cut short
    ("~/claude-scratch/…/scratchpad", "x", 1, None),  # the repo's folder dropped
    ("~/git/personal/ai-config", "", -1, None),       # outside a repo
])
def test_dir_text_colors_the_repo(p, repo, k, want):
    t = sl.dir_text(p, repo, k)
    assert t.plain == p
    lilac = [s for s, style in t.parts if style == sl.NAME]
    assert lilac == ([want] if want else [])


def test_find_repo(tmp_path):
    (tmp_path / "ai-config" / ".git").mkdir(parents=True)
    (tmp_path / "ai-config" / "foobar").mkdir()
    assert sl.find_repo(str(tmp_path / "ai-config")) == ("ai-config", 0)
    assert sl.find_repo(str(tmp_path / "ai-config" / "foobar")) == ("ai-config", 1)
    assert sl.find_repo(str(tmp_path)) == ("", -1)


@pytest.mark.parametrize("v,bare,want", [
    ("200000", False, 200_000), ("200k", False, 200_000), ("1M", False, 1_000_000), ("0.5m", False, 500_000),
    ("400", False, None), ("400", True, 400_000), ("2m", False, None), ("50k", False, None),
    ("", False, None), ("abc", False, None), ("1e5", False, None),
])
def test_to_tokens(v, bare, want):
    assert sl.to_tokens(v, bare) == want


@pytest.mark.parametrize("win,mid,env,settings,want", [
    (200_000, "", {}, {}, 167_000),
    (200_000, "", {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"}, {}, 90_000),
    (200_000, "", {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "0"}, {}, 167_000),
    (200_000, "", {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "150"}, {}, 167_000),
    (1_000_000, "", {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "300k"}, {}, 267_000),
    (1_000_000, "m", {}, {"autoCompactWindow": 400, "modelSettings": {"m": {"autoCompactWindow": "500k"}}}, 467_000),
    (1_000_000, "x", {}, {"autoCompactWindow": 400, "modelSettings": {"m": {"autoCompactWindow": "500k"}}}, 367_000),
    (200_000, "", {}, {"autoCompactWindow": "400k"}, 167_000),
    (1_000_000, "", {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "300k"}, {"autoCompactWindow": "500k"}, 267_000),
])
def test_ac_threshold(win, mid, env, settings, want):
    assert sl.ac_threshold(win, mid, env, settings) == want


@pytest.mark.parametrize("pct,left,want", [
    (49, 10_040, 111),      # 49% used, 44% of the window gone
    (10, 9_000, 20),        # half the window gone
    (5, 18_000 - 600, None),  # 10 minutes in: too early to say
    (0, 0, None),           # no reset known
])
def test_pace(pct, left, want):
    assert sl.pace(pct, NOW + left if left else 0, 5 * 3600, NOW) == want


def test_merge_limits_keeps_the_newest():
    old = json.dumps({"five": {"pct": 30, "reset": 100}, "seven": {"pct": 60, "reset": 500}})
    text, five, seven = sl.merge_limits(old, (10, 200), (50, 500))
    assert five == (10, 200)   # a later reset is a newer window
    assert seven == (60, 500)  # a first reading in the same window may be stale
    assert json.loads(text) == {"five": {"pct": 10, "reset": 200}, "seven": {"pct": 60, "reset": 500}}
    assert " " not in text


def test_merge_limits_takes_a_changed_reading_even_when_lower():
    # Using a limit reset drops the usage and keeps the window's end.
    old = json.dumps({"five": {"pct": 2, "reset": 100}, "seven": {"pct": 99, "reset": 500}})
    _, five, seven = sl.merge_limits(old, (2, 100), (8, 500), seen=((2, 100), (99, 500)))
    assert five == (2, 100) and seven == (8, 500)


def test_merge_limits_ignores_an_unchanged_reading():
    # An idle session still holds the 99% from before the reset.
    old = json.dumps({"five": {"pct": 2, "reset": 100}, "seven": {"pct": 8, "reset": 500}})
    _, _, seven = sl.merge_limits(old, (2, 100), (99, 500), seen=((2, 100), (99, 500)))
    assert seven == (8, 500)


def test_merge_limits_keeps_the_pooled_reading_when_the_payload_has_none():
    old = json.dumps({"five": {"pct": 2, "reset": 100}, "seven": {"pct": 8, "reset": 500}})
    _, five, seven = sl.merge_limits(old, (0, 0), (0, 0), seen=((2, 100), (8, 500)))
    assert five == (2, 100) and seven == (8, 500)


def test_pool_limits_remembers_what_each_session_saw(tmp_path, monkeypatch):
    monkeypatch.setattr(sl, "CACHE", str(tmp_path / "cache"))
    assert sl.pool_limits("idle", (2, 100), (99, 500)) == ((2, 100), (99, 500))
    assert sl.pool_limits("busy", (2, 100), (99, 500)) == ((2, 100), (99, 500))
    # The busy session hears from the API after a limit reset. The idle one
    # redraws with what it had, and shows the busy one's number.
    assert sl.pool_limits("busy", (3, 100), (8, 500)) == ((3, 100), (8, 500))
    assert sl.pool_limits("idle", (2, 100), (99, 500)) == ((3, 100), (8, 500))
    assert sl.pool_limits("busy", (3, 100), (8, 500)) == ((3, 100), (8, 500))


def test_merge_limits_starts_from_nothing():
    _, five, seven = sl.merge_limits("{}", (5, 100), (0, 0))
    assert five == (5, 100) and seven == (0, 0)


def test_merge_limits_skips_a_broken_file():
    assert sl.merge_limits("not json", (5, 100), (0, 0)) is None


def test_count_turns():
    data = b'{"promptId":"a"}\n{"promptId":"a"}\n{"promptId":"b"}\n{"promptId":"a"}\n'
    assert sl.count_turns(data, "") == (2, '"promptId":"a"')
    # The last prompt of the previous read isn't counted again.
    assert sl.count_turns(b'{"promptId":"a"}{"promptId":"c"}', '"promptId":"a"') == (1, '"promptId":"c"')
    assert sl.count_turns(b"", '"promptId":"z"') == (0, '"promptId":"z"')


def test_read_turns_reads_only_what_was_added(tmp_path, monkeypatch):
    monkeypatch.setattr(sl, "CACHE", str(tmp_path / "cache"))
    t = tmp_path / "t.jsonl"
    t.write_bytes(b'{"promptId":"a"}\n{"promptId":"b"}\n')
    assert sl.read_turns(str(t), "s") == 2
    with t.open("ab") as f:
        f.write(b'{"promptId":"b"}\n{"promptId":"c"}\n')
    assert sl.read_turns(str(t), "s") == 3
    t.write_bytes(b'{"promptId":"x"}\n')  # a shorter file is a new transcript
    assert sl.read_turns(str(t), "s") == 1


def test_bar_shows_a_sliver():
    assert [c for c, _ in sl.bar(1, 1000, sl.OK, 10)].count("▰") == 1
    assert [c for c, _ in sl.bar(0, 1000, sl.OK, 10)].count("▰") == 0
    assert [c for c, _ in sl.bar(2000, 1000, sl.OK, 10)].count("▰") == 10


def test_jround_rounds_halves_away_from_zero():
    assert [sl.jround(x) for x in (0.5, 1.5, 2.5, -0.5, 2.4, None)] == [1, 2, 3, -1, 2, 0]


# --- End to end ---
def test_script_prints_five_rows_anywhere(tmp_path):
    """collect() reads macOS commands; elsewhere they are missing and the script
    must still print, and exit 0, since Claude Code hides the line otherwise."""
    payload = {"model": {"display_name": "Opus 5.5"}, "effort": {"level": "high"},
               "context_window": {"total_input_tokens": 50_000, "context_window_size": 200_000},
               "session_id": "abc", "workspace": {"current_dir": str(tmp_path)}}
    env = {"HOME": str(tmp_path), "PATH": os.environ.get("PATH", ""), "COLUMNS": "145", "LINES": "66"}
    script = os.path.join(os.path.dirname(__file__), "..", "claude", "statusline.py")
    p = subprocess.run([sys.executable, script], input=json.dumps(payload).encode(), env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    assert p.returncode == 0
    out = p.stdout.decode()
    assert "statusline.py:" not in out, out
    assert len(out.split("\n")) == 5


def test_script_survives_a_bad_payload(tmp_path):
    env = {"HOME": str(tmp_path), "PATH": os.environ.get("PATH", "")}
    script = os.path.join(os.path.dirname(__file__), "..", "claude", "statusline.py")
    p = subprocess.run([sys.executable, script], input=b"not json", env=env,
                       stdout=subprocess.PIPE, timeout=30)
    assert p.returncode == 0 and p.stdout
