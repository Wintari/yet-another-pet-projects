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


def _cross_file_parts() -> tuple[generate.AvpSpec, generate.AvpSpec, generate.GroupSpec]:
    grammar = make_cross_file_grammar()
    return grammar.avps[0], grammar.avps[1], grammar.groups[0]


def add_usage_message(grammar: generate.Grammar, field_names: tuple[str, ...]) -> generate.Grammar:
    fields = tuple(generate.FieldSpec(name, "optional", 0, 1, 1) for name in field_names)
    message = generate.MessageSpec(
        name="test-message",
        code=999,
        application_id=1,
        kind="Request",
        fields=fields,
        source=grammar.avps[0].source,
        line=1,
        full_name="Test-Request",
        bindings=(generate.MessageBinding("example", 1),),
    )
    return generate.dataclasses.replace(grammar, messages=(message,))


class GenerateFilesTests(unittest.TestCase):
    def test_unreferenced_avps_are_not_generated(self) -> None:
        grammar = make_cross_file_grammar()
        outputs = generate.generate_files(grammar, "test")
        self.assertEqual(set(outputs), {
            pathlib.Path("fastdiam/dictionary/avps/common.hpp"),
            pathlib.Path("fastdiam/dictionary/avps/ietf/common.hpp"),
            pathlib.Path("fastdiam/dictionary/avps/3gpp/common.hpp"),
        })
        all_text = "\n".join(outputs.values())
        self.assertNotIn("using LeafAvp", all_text)
        self.assertNotIn("using GroupedAvp", all_text)
        self.assertEqual(set(generate.unused_avps(grammar)), {"Leaf-Avp", "Grouped-Avp"})
        self.assertNotIn("namespace fastdiam", all_text)

    def test_enumerated_values_are_emitted(self) -> None:
        leaf, grouped, grouped_data = _cross_file_parts()
        enum_avp = generate.AvpSpec(
            name="Test-Enum",
            code=102,
            vendor=0,
            wire_type="Enumerated",
            must="M",
            may="",
            should_not="",
            must_not="",
            source="3GPP TS 29.272 V18.6.0 §7.3.1",
            line=4,
        )
        enum = generate.EnumSpec(
            name="Test-Enum",
            source="3GPP TS 29.272 V18.6.0 §7.3.1",
            members=(generate.EnumMemberSpec("One", 1, "ONE"), generate.EnumMemberSpec("Two", 2, "TWO")),
        )
        grammar = generate.Grammar(
            avps=(leaf, grouped, enum_avp),
            groups=(grouped_data,),
            messages=(),
            enumerations=(enum,),
        )
        grammar = add_usage_message(grammar, ("Test-Enum",))
        output = next(text for text in generate.generate_files(grammar, "test").values() if "enum class TestEnum" in text)
        self.assertIn("enum class TestEnum : std::uint32_t", output)
        self.assertIn("One = 1, // ONE", output)
        self.assertIn("Two = 2, // TWO", output)

    def test_missing_enum_catalog_entry_is_rejected(self) -> None:
        leaf, grouped, grouped_data = _cross_file_parts()
        enum_avp = generate.AvpSpec(
            name="Test-Enum", code=102, vendor=0, wire_type="Enumerated",
            must="M", may="", should_not="", must_not="",
            source="3GPP TS 29.272 V18.6.0 §7.3.1", line=4,
        )
        grammar = generate.Grammar(avps=(leaf, grouped, enum_avp), groups=(grouped_data,), messages=())
        with self.assertRaises(generate.GrammarError):
            generate.generate_files(grammar, "test")


    def test_field_name_allows_underscore(self) -> None:
        field = generate._parse_field("[ GBA_U-Awareness-Indicator ]", 1)
        self.assertEqual(field.name, "GBA_U-Awareness-Indicator")

    def test_wildcard_avp_renders_repeated_raw_avp(self) -> None:
        field = generate._parse_field("* [ AVP ]", 1)
        self.assertEqual(
            generate._field_declaration(field),
            "Repeated<RawAvp, 0, std::numeric_limits<std::size_t>::max()> extraAvps;",
        )
        self.assertEqual(
            generate._field_declaration(field, "avps"),
            "Repeated<RawAvp, 0, std::numeric_limits<std::size_t>::max()> avps;",
        )


    def test_message_header_uses_cpp20_nested_namespace(self) -> None:
        avp = generate.AvpSpec(
            name="Test-Avp",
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
        message = generate.MessageSpec(
            name="test-message",
            code=999,
            application_id=1,
            kind="Request",
            fields=(generate.FieldSpec("Test-Avp", "required", 1, 1, 2),),
            source="RFC 6733 §4.2",
            line=2,
            full_name="Test-Request",
            bindings=(generate.MessageBinding("example", 1),),
        )
        grammar = generate.Grammar(avps=(avp,), groups=(), messages=(message,))
        outputs = generate.generate_files(grammar, "test")
        message_text = next(text for path, text in outputs.items() if path.parts[2] == "messages")
        avp_text = next(text for text in outputs.values() if "using TestAvp" in text)
        self.assertIn("namespace fastdiam::example\n{", message_text)
        self.assertNotIn("namespace fastdiam\n{", message_text)
        self.assertNotIn("namespace example\n{", message_text)
        self.assertIn("namespace fastdiam\n{", avp_text)

    def test_usage_classified_avp_headers_real_grammar(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.combine_grammars([generate.parse_source(p) for p in sorted(base.glob("*.md"))])
        grammar = generate.dataclasses.replace(
            grammar,
            enumerations=tuple(e for p in sorted(base.glob("*-enumerations.json")) for e in generate.load_enumerations(p)),
            flags=tuple(e for p in sorted(base.glob("*-flags.json")) for e in generate.load_flags(p)),
        )
        outputs = generate.generate_files(grammar, "test")
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/common.hpp"), outputs)
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/3gpp/s6m/common.hpp"), outputs)
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/3gpp/s6m/sir.hpp"), outputs)
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/3gpp/common.hpp"), outputs)
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/ietf/common.hpp"), outputs)
        self.assertIn(pathlib.Path("fastdiam/dictionary/avps/etsi/common.hpp"), outputs)
        self.assertEqual(set(generate.unused_avps(grammar)), {
            "3GPP-OC-Rating-Group",
            "3GPP-OC-Request-Type",
            "3GPP-OC-Specific-Reduction",
            "API-Content",
            "API-Direction",
            "API-Identifier",
            "API-Invocation-Timestamp",
            "API-Network-Service-Node",
            "API-Result-Code",
            "API-Size",
            "Application-Server-ID",
            "Application-Service-Type",
            "Application-Session-ID",
            "Authorized-QoS",
            "Content-ID",
            "Content-provider-ID",
            "Credit-Control",
            "Delivery-Status",
            "Discoveree-UE-HPLMN-Identifier",
            "Discoveree-UE-VPLMN-Identifier",
            "Discoverer-UE-HPLMN-Identifier",
            "Discoverer-UE-VPLMN-Identifier",
            "Event-Charging-TimeStamp",
            "Exposure-Function-API-Information",
            "Filter-Id",
            "MCData-ID",
            "MCPTT-ID",
            "MCVideo-ID",
            "Match-Timestamp",
            "Monitored-PLMN-Identifier",
            "Monitoring-Event-Configuration-Activity",
            "Monitoring-Event-Functionality",
            "Monitoring-Event-Information",
            "Monitoring-Event-Report-Data",
            "Monitoring-Event-Report-Number",
            "Monitoring-Time",
            "Multi-Round-Time-Out",
            "Number-Of-Messages-Successfully-Exploded",
            "Number-Of-Messages-Successfully-Sent",
            "ProSe-Functionality",
            "Redirect-Server",
            "Restriction-Filter-Rule",
            "SCEF-Address",
            "Session-Binding",
            "Session-Server-Failover",
            "Subscriber-Role",
            "Supported-Applications",
            "TLTRI",
            "Total-Number-Of-Messages-Exploded",
            "Total-Number-Of-Messages-Sent",
            "Trust-Relationship-Update",
            "UE-Status",
        })
        messages = [
            path
            for path in outputs
            if path.parts[2] == "messages" and path.name not in {"errorAnswer.hpp", "errorAnswerData.hpp"}
        ]
        self.assertTrue(messages)
        for message_path in messages:
            local_avp = pathlib.Path(*("fastdiam", "dictionary", "avps"), *message_path.parts[3:])
            self.assertIn(local_avp, outputs)
        self.assertFalse(any(path.name.startswith("ts") for path in outputs))
        composer = outputs[pathlib.Path("fastdiam/dictionary/avps/3gpp/cx/maa.hpp")]
        self.assertNotIn("namespace fastdiam", composer)
        self.assertNotIn("#include <cstddef>", composer)
        self.assertIn("#include <fastdiam/dictionary/avps/3gpp/cx/common.hpp>", composer)
        all_text = "\n".join(outputs.values())
        self.assertNotIn("Repeated<RawAvp", all_text)
        self.assertIn("using FailedAvpAvp", all_text)
        self.assertIn("Avp<279, 0, OctetString", all_text)
        self.assertIn("using QosParametersAvp", all_text)
        self.assertIn("Avp<576, 0, OctetString", all_text)
        self.assertNotIn("struct FailedAvp", all_text)
        self.assertNotIn("struct QosParameters", all_text)

    def test_real_source_covers_rfc6733(self) -> None:
        sources = sorted((pathlib.Path(__file__).resolve().parent / "sources").glob("*.md"))
        grammar = generate.combine_grammars([generate.parse_source(path) for path in sources])
        rfc_avps = [avp for avp in grammar.avps if avp.source.startswith("RFC 6733 ")]
        rfc_messages = [message for message in grammar.messages if message.source.startswith("RFC 6733 ")]
        self.assertEqual(len(rfc_avps), 49)
        self.assertEqual(len(rfc_messages), 14)
        inband_security_id = next(avp for avp in rfc_avps if avp.name == "Inband-Security-Id")
        self.assertEqual(inband_security_id.must, "M")
        self.assertEqual(sum(message.application_id is None for message in rfc_messages), 8)
        self.assertEqual(sum(message.proxiable for message in rfc_messages), 8)
        self.assertFalse(next(message for message in rfc_messages if message.name == "Cer").proxiable)
        self.assertTrue(next(message for message in rfc_messages if message.name == "Rar").proxiable)
        self.assertNotIn("Failed-AVP", {group.name for group in grammar.groups})
        self.assertNotIn("QoS-Parameters", {group.name for group in grammar.groups})
        failed_avp = next(avp for avp in grammar.avps if avp.name == "Failed-AVP")
        qos_parameters = next(avp for avp in grammar.avps if avp.name == "QoS-Parameters")
        self.assertEqual(failed_avp.wire_type, "OctetString")
        self.assertEqual(qos_parameters.wire_type, "OctetString")

    def test_rfc6733_error_answer_types_generated(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.combine_grammars([generate.parse_source(p) for p in sorted(base.glob("*.md"))])
        grammar = generate.dataclasses.replace(
            grammar,
            enumerations=tuple(e for p in sorted(base.glob("*-enumerations.json")) for e in generate.load_enumerations(p)),
            flags=tuple(e for p in sorted(base.glob("*-flags.json")) for e in generate.load_flags(p)),
        )
        outputs = generate.generate_files(grammar, "test")
        error_answer_path = pathlib.Path("fastdiam/dictionary/messages/ietf/any/errorAnswer.hpp")
        self.assertIn(error_answer_path, outputs)
        self.assertNotIn(pathlib.Path("fastdiam/dictionary/messages/ietf/common/errorAnswerData.hpp"), outputs)
        error_answer = outputs[error_answer_path]
        self.assertIn("namespace fastdiam::any", error_answer)
        self.assertIn("struct ErrorAnswerData", error_answer)
        self.assertIn("Optional<SessionIdAvp> sessionId;", error_answer)
        self.assertIn("Required<ResultCodeAvp> resultCode;", error_answer)
        self.assertNotIn("RawAvp", error_answer)
        self.assertIn("using ErrorAnswer =", error_answer)
        self.assertIn(
            "Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, ProxiablePolicy::Allowed>", error_answer
        )
        cer = outputs[pathlib.Path("fastdiam/dictionary/messages/ietf/common/cer.hpp")]
        cea = outputs[pathlib.Path("fastdiam/dictionary/messages/ietf/common/cea.hpp")]
        self.assertNotIn("CapabilitiesExchangeError", cer)
        self.assertNotIn("CapabilitiesExchangeError", cea)
        self.assertNotIn("ErrorAnswerData", cea)
        self.assertIn("MessageType::Request, ProxiablePolicy::NotAllowed>", cer)


    def test_rfc6733_registry_fully_covers_grammar(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.parse_source(base / "rfc6733.md")
        registries = generate.load_registries([base / "rfc6733-registry.json"])
        self.assertEqual(generate.registry_issues(grammar, registries), [])

    def test_registry_accepts_explicit_alias(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.parse_source(base / "rfc6733.md")
        registries = generate.load_registries([base / "rfc6733-registry.json"])
        original = grammar.avps[0]
        entry = next(
            item for item in registries[0]["avpCodes"]
            if (item["code"], item["vendor"]) == (original.code, original.vendor)
        )
        entry["aliases"] = ["Aliased-" + original.name]
        grammar = generate.dataclasses.replace(
            grammar, avps=(generate.dataclasses.replace(original, name=entry["aliases"][0]), *grammar.avps[1:])
        )
        self.assertEqual(generate.registry_issues(grammar, registries), [])

    def test_registry_detects_mismatched_name(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.parse_source(base / "rfc6733.md")
        registries = generate.load_registries([base / "rfc6733-registry.json"])
        broken = generate.dataclasses.replace(grammar.avps[0], name="Wrong-Name")
        grammar = generate.dataclasses.replace(grammar, avps=(broken, *grammar.avps[1:]))
        issues = generate.registry_issues(grammar, registries)
        self.assertTrue(any(issue.startswith("Wrong-Name: registry says ") for issue in issues))


    def test_unsigned32_named_value_enum_is_used_as_value_type(self) -> None:
        avp = generate.AvpSpec(
            name="Test-Named-Value",
            code=9998,
            vendor=0,
            wire_type="Unsigned32",
            must="M",
            may="",
            should_not="",
            must_not="",
            source="RFC 6733 §4.2",
            line=1,
        )
        enumeration = generate.EnumSpec(
            "Test-Named-Value",
            "RFC 6733 §4.2",
            (
                generate.EnumMemberSpec("First", 1, "FIRST"),
                generate.EnumMemberSpec("Third", 3, "THIRD"),
            ),
        )
        grammar = generate.Grammar(avps=(avp,), groups=(), messages=(), enumerations=(enumeration,))
        grammar = add_usage_message(grammar, ("Test-Named-Value",))
        output = next(text for text in generate.generate_files(grammar, "test").values() if "enum class TestNamedValue" in text)
        self.assertIn("enum class TestNamedValue : std::uint32_t", output)
        self.assertIn("First = 1, // FIRST", output)
        self.assertIn("using TestNamedValueAvp = Avp<9998, 0, TestNamedValue,", output)
        self.assertNotIn("using TestNamedValue =", output)

    def _flag_grammar(self, *, bits=None):
        avp = generate.AvpSpec(
            name="Test-Flags",
            code=9999,
            vendor=0,
            wire_type="Unsigned32",
            must="V",
            may="",
            should_not="",
            must_not="M",
            source="RFC 6733 §4.2",
            line=1,
        )
        if bits is None:
            bits = (
                generate.FlagBitSpec(0, "Enabled", "Enabled"),
                generate.FlagBitSpec(2, "Feature", "Feature"),
            )
        flag = generate.FlagSpec("Test-Flags", "RFC 6733 §4.2", tuple(bits))
        return generate.Grammar(avps=(avp,), groups=(), messages=(), flags=(flag,))

    def test_real_flag_catalog_covers_all_flag_avps(self) -> None:
        base = pathlib.Path(__file__).resolve().parent / "sources"
        grammar = generate.combine_grammars([generate.parse_source(p) for p in sorted(base.glob("*.md"))])
        flags = tuple(flag for path in sorted(base.glob("*-flags.json")) for flag in generate.load_flags(path))
        self.assertEqual(len(flags), 111)
        self.assertEqual(sum(len(flag.bits) for flag in flags), 466)
        self.assertIn("SIR-Flags", {flag.name for flag in flags})
        self.assertNotIn("TCP-Flag-Type", {flag.name for flag in flags})

    def test_explicitly_empty_flag_catalog_is_allowed(self) -> None:
        grammar = add_usage_message(self._flag_grammar(bits=()), ("Test-Flags",))
        self.assertIn("BitMask<TestFlags>", next(
            text for text in generate.generate_files(grammar, "test").values()
            if "enum class TestFlags" in text
        ))

    def test_flag_catalog_generates_enum_and_flags_value_type(self) -> None:
        grammar = add_usage_message(self._flag_grammar(), ("Test-Flags",))
        output = next(text for text in generate.generate_files(grammar, "test").values() if "enum class TestFlags" in text)
        self.assertIn("enum class TestFlags : std::uint32_t", output)
        self.assertIn("Enabled = 1U << 0, // Enabled", output)
        self.assertIn("Feature = 1U << 2, // Feature", output)
        self.assertIn("BitMask<TestFlags>", output)
        self.assertIn("#include <fastdiam/codec/bitMask.hpp>", output)

    def test_missing_flag_catalog_is_rejected(self) -> None:
        grammar = self._flag_grammar()
        grammar = generate.dataclasses.replace(grammar, flags=())
        with self.assertRaises(generate.GrammarError):
            generate.generate_files(grammar, "test")

    def test_flag_bit_out_of_range_is_rejected(self) -> None:
        grammar = self._flag_grammar(bits=(generate.FlagBitSpec(32, "TooHigh", "Too high"),))
        with self.assertRaises(generate.GrammarError):
            generate.generate_files(grammar, "test")

if __name__ == "__main__":
    unittest.main()
