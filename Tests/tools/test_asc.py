#!/usr/bin/env python3
"""tools/asc.py gamecenter names the boards the app submits to. No network: the tool is only
imported, with no settings, and the app's ids and titles are read from its source as text.

    python3 -I Tests/tools/test_asc.py
"""
import importlib.util
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_tool():
    sys.dont_write_bytecode = True                      # leave no __pycache__ beside the tool
    os.environ["ASC_ENV"] = os.devnull                  # no key, no issuer: nothing it could call with
    spec = importlib.util.spec_from_file_location("asc", os.path.join(ROOT, "tools", "asc.py"))
    asc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(asc)
    return asc


def app_boards():
    """GameCenter.Board's cases, as (id, title), in the order the app declares them."""
    with open(os.path.join(ROOT, "Sources", "FreeCell", "GameCenter.swift"), encoding="utf-8") as f:
        source = f.read()
    ids = dict(re.findall(r'case (\w+) = "([^"]+)"', source))
    titles = dict(re.findall(r'case \.(\w+): "([^"]+)"', source))
    return [(ids[case], titles[case]) for case in ids]


class GameCenterBoards(unittest.TestCase):
    def test_the_tool_names_the_boards_the_app_submits_to(self):
        boards = app_boards()
        self.assertEqual(len(boards), 4)
        self.assertEqual(load_tool().LEADERBOARDS, boards)

    def test_a_time_in_seconds_ranks_lowest_first(self):
        attributes = load_tool().LEADERBOARD_ATTRIBUTES
        self.assertEqual(attributes["scoreSortType"], "ASC")
        self.assertEqual(attributes["defaultFormatter"], "ELAPSED_TIME_SECOND")


if __name__ == "__main__":
    unittest.main()
