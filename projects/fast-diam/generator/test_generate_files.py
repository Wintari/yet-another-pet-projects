#!/usr/bin/env python3
"""Unit tests for generated include dependencies."""

from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import generate


def make_cross_file_grammar() -> generate.Grammar:
    leaf = generate.AvpSpec(
        name="Leaf-Avp",
        code=100,
        vendor=0,
        wire_type="Unsigned32",
        must="M",
        may="",
        should_not="",
        must_not="",
        source="RFC 6733 §4.2",
        line=1,
    )
    grouped = generate.AvpSpec(
        name="Grouped-Avp",
        code=101,
        vendor=0,
        wire_type="Grouped",
        must="M",
        may="",
        should_not="",
        must_not="",
        source="3GPP TS 29.272 V18.6.0 §7.3.1",
        line=2,
    )
    grouped_data = generate.GroupSpec(
        name="Grouped-Avp",
        fields=(generate.FieldSpec("Leaf-Avp", "required", 1, 1, 3),),
        source="3GPP TS 29.272 V18.6.0 §7.3.1",
        line=2,
    )
    return generate.Grammar(avps=(leaf, grouped), groups=(grouped_data,), messages=())


class GenerateFilesTests(unittest.TestCase):
    def test_cross_file_grouped_dependency_is_included(self) -> None:
        outputs = generate.generate_files(make_cross_file_grammar(), "test")
        grouped_header = outputs[pathlib.Path("fastdiam/avps/3gpp/ts29272.hpp")]
        self.assertIn("#include <fastdiam/avps/ietf/base.hpp>", grouped_header)
        self.assertNotIn("#include <fastdiam/avps/3gpp/ts29272.hpp>", grouped_header)

    def test_same_file_grouped_dependency_is_not_self_included(self) -> None:
        outputs = generate.generate_files(make_cross_file_grammar(), "test")
        leaf_header = outputs[pathlib.Path("fastdiam/avps/ietf/base.hpp")]
        self.assertNotIn("#include <fastdiam/avps/ietf/base.hpp>", leaf_header)


if __name__ == "__main__":
    unittest.main()