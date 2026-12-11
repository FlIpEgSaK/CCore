"""Tests for the map-loading command-line entry point."""

from pathlib import Path

import pytest

from main import main


MAP_FILE = Path(__file__).parent / "maps" / "easy" / "01_linear_path.txt"


def test_main_prints_turn_schedule(capsys: pytest.CaptureFixture[str]) -> None:
    """Print the simulation schedule when a map is valid."""
    result = main([str(MAP_FILE)])
    output = capsys.readouterr()

    assert result == 0
    assert "D1-waypoint1" in output.out
    assert not output.err


def test_visual_mode_colors_tokens_with_destination_zone_metadata(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Apply parsed zone colors to movement tokens in visual mode."""
    result = main([str(MAP_FILE), "--visual"])
    output = capsys.readouterr()

    assert result == 0
    assert "\033[34mD1-waypoint1\033[0m" in output.out
    assert "\033[31mD1-goal\033[0m" in output.out
    assert not output.err


def test_capacity_info_goes_to_stderr_without_changing_schedule_output(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Keep schedule stdout intact when requesting the capacity report."""
    result = main(["--capacity-info", str(MAP_FILE)])
    output = capsys.readouterr()

    assert result == 0
    assert "D1-waypoint1" in output.out
    assert "Zonas:" in output.err
    assert "waypoint1: 1 drone" in output.err
    assert "start-waypoint1: 1 drone por turno" in output.err


def test_main_reports_usage_without_a_map(capsys: pytest.CaptureFixture[str]) -> None:
    """Return a non-zero status and show usage for invalid argument count."""
    result = main([])
    output = capsys.readouterr()

    assert result != 0
    assert "Usage: python3 main.py <map_file>" in output.err
    assert "Traceback" not in output.err


def test_main_reports_file_errors_without_traceback(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Return a non-zero status and a line-numbered message for a missing map."""
    result = main([str(MAP_FILE.with_name("missing.txt"))])
    output = capsys.readouterr()

    assert result != 0
    assert "Line 1:" in output.err
    assert "Traceback" not in output.err
