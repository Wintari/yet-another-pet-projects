#!/usr/bin/env python3
"""Unit tests for AVP flag rule validation in the generator."""

from __future__ import annotations

import itertools
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import generate


def make_avp(must: str = "", may: str = "", should_not: str = "", must_not: str = "") -> generate.AvpSpec:
    return generate.AvpSpec(
        name="Test-Avp",
        code=1,
        vendor=0,
        wire_type="Unsigned32",
        must=must,
        may=may,
        should_not=should_not,
        must_not=must_not,
        source="RFC 6733 §4.2",
        line=1,
    )


class FlagRulesTests(unittest.TestCase):
    def test_single_letter_conflict_is_rejected(self) -> None:
        with self.assertRaises(generate.GrammarError):
            generate._flag_arguments(make_avp(must="M", must_not="M"), "test")

    def test_single_letter_conflict_in_every_column_pair_is_rejected(self) -> None:
        for left, right in itertools.combinations(range(4), 2):
            columns = ["", "", "", ""]
            columns[left] = "P"
            columns[right] = "P"
            with self.subTest(left=left, right=right):
                with self.assertRaises(generate.GrammarError):
                    generate._flag_arguments(make_avp(*columns), "test")

    def test_disjoint_flag_columns_are_accepted(self) -> None:
        flags, mask = generate._flag_arguments(make_avp(must="M", must_not="P"), "test")
        self.assertEqual(flags, "AvpFlag::Mandatory")
        self.assertEqual(mask, "AvpFlag::Mandatory | AvpFlag::Protected")

    def test_vendor_flag_in_must_is_accepted(self) -> None:
        flags, mask = generate._flag_arguments(make_avp(must="VM"), "test")
        self.assertEqual(flags, "AvpFlag::Mandatory")
        self.assertEqual(mask, "AvpFlag::Mandatory")


if __name__ == "__main__":
    unittest.main()