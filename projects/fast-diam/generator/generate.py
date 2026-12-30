#!/usr/bin/env python3
"""Generate the RFC 6733 Diameter Base Protocol C++ model from reviewed CCF/AVP sources."""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import json
import pathlib
import re
import shutil
import subprocess
import sys


class GrammarError(Exception):
    pass


@dataclasses.dataclass(frozen=True)
class FieldSpec:
    name: str
    qualifier: str
    min_count: int
    max_count: int | None
    line: int


@dataclasses.dataclass(frozen=True)
class AvpSpec:
    name: str
    code: int
    vendor: int
    wire_type: str
    must: str
    may: str
    should_not: str
    must_not: str
    source: str
    line: int


@dataclasses.dataclass(frozen=True)
class GroupSpec:
    name: str
    fields: tuple[FieldSpec, ...]
    source: str
    line: int


@dataclasses.dataclass(frozen=True)
class MessageBinding:
    interface: str
    application_id: int | None


@dataclasses.dataclass(frozen=True)
class MessageSpec:
    name: str
    code: int
    application_id: int | None
    kind: str
    fields: tuple[FieldSpec, ...]
    source: str
    line: int
    full_name: str | None = None
    bindings: tuple[MessageBinding, ...] = ()
    proxiable: bool = False

@dataclasses.dataclass(frozen=True)
class EnumMemberSpec:
    name: str
    value: int
    label: str


@dataclasses.dataclass(frozen=True)
class EnumSpec:
    name: str
    source: str
    members: tuple[EnumMemberSpec, ...]
    open: bool = False


@dataclasses.dataclass(frozen=True)
class FlagBitSpec:
    bit: int
    name: str
    label: str


@dataclasses.dataclass(frozen=True)
class FlagSpec:
    name: str
    source: str
    bits: tuple[FlagBitSpec, ...]


@dataclasses.dataclass(frozen=True)
class Grammar:
    avps: tuple[AvpSpec, ...]
    groups: tuple[GroupSpec, ...]
    messages: tuple[MessageSpec, ...]
    enumerations: tuple[EnumSpec, ...] = ()
    flags: tuple[FlagSpec, ...] = ()


PRIMITIVE_TYPES = {
    "Unsigned32": "Unsigned32",
    "Unsigned64": "Unsigned64",
    "Integer32": "Integer32",
    "Integer64": "Integer64",
    "Float32": "Float32",
    "Float64": "Float64",
    "UTF8String": "UTF8String",
    "OctetString": "OctetString",
    "DiamIdent": "DiameterIdentity",
    "DiameterIdentity": "DiameterIdentity",
    "DiameterURI": "DiameterURI",
    "IPFilterRule": "IPFilterRule",
    "Address": "Address",
    "Time": "Time",
}

FIELD_RE = re.compile(r"^\s*(?:(\*)|(\d+)\s*\*\s*(\d*))?\s*([\[{<])\s*([A-Za-z0-9_-]+)\s*([\]}>])\s*$")

ERROR_ANSWER_FIELDS = (
    FieldSpec("Session-Id", "optional", 0, 1, 0),
    FieldSpec("Origin-Host", "required", 1, 1, 0),
    FieldSpec("Origin-Realm", "required", 1, 1, 0),
    FieldSpec("Result-Code", "required", 1, 1, 0),
    FieldSpec("Origin-State-Id", "optional", 0, 1, 0),
    FieldSpec("Error-Message", "optional", 0, 1, 0),
    FieldSpec("Error-Reporting-Host", "optional", 0, 1, 0),
    FieldSpec("Failed-AVP", "optional", 0, 1, 0),
    FieldSpec("Experimental-Result", "optional", 0, 1, 0),
    FieldSpec("Proxy-Info", "repeated", 0, None, 0),
)

ERROR_ANSWER_DATA_PATH = pathlib.Path("fastdiam/messages/ietf/common/errorAnswerData.hpp")


def _check_source(source: str, where: str) -> None:
    if not source or "§" not in source:
        raise GrammarError(f"{where}: missing source reference with document, version and section")
    has_rfc = re.search(r"RFC\s+\d+", source) is not None
    has_ts = re.search(r"TS\s+\d+\.\d+\s+V\d+\.\d+\.\d+", source) is not None
    has_etsi = re.search(r"ES\s+\d+\s+\d+\s+V\d+\.\d+\.\d+", source) is not None
    if not (has_rfc or has_ts or has_etsi):
        raise GrammarError(f"{where}: source must name an RFC, 3GPP TS or ETSI ES with a version and section")


def _parse_field(line: str, line_no: int) -> FieldSpec:
    match = FIELD_RE.match(line)
    if match is None:
        raise GrammarError(f"line {line_no}: invalid CCF field: {line.strip()}")
    opening = match.group(4)
    closing = match.group(6)
    if {("[", "]"): 1, ("{", "}"): 1, ("<", ">"): 1}.get((opening, closing)) is None:
        raise GrammarError(f"line {line_no}: mismatched CCF brackets: {line.strip()}")
    name = match.group(5)
    repeated = match.group(1) is not None or match.group(2) is not None
    if repeated:
        low_text = match.group(2) or "0"
        high_text = match.group(3) or ""
        min_count = int(low_text)
        max_count = int(high_text) if high_text else None
        if max_count is not None and min_count > max_count:
            raise GrammarError(f"line {line_no}: repeated minimum exceeds maximum: {line.strip()}")
        return FieldSpec(name, "repeated", min_count, max_count, line_no)
    if opening == "[":
        return FieldSpec(name, "optional", 0, 1, line_no)
    return FieldSpec(name, "required", 1, 1, line_no)


def _read_fenced_block(lines: list[str], index: int) -> tuple[list[str], int]:
    while index < len(lines) and not lines[index].strip().startswith("```"):
        index += 1
    if index == len(lines):
        raise GrammarError("missing fenced CCF block")
    index += 1
    block: list[str] = []
    while index < len(lines) and not lines[index].strip().startswith("```"):
        if lines[index].strip():
            block.append(lines[index].strip())
        index += 1
    if index == len(lines):
        raise GrammarError("unterminated fenced CCF block")
    return block, index + 1


def _parse_ccf_fields(block: list[str], first_line: int) -> tuple[FieldSpec, ...]:
    return tuple(_parse_field(line, first_line + offset) for offset, line in enumerate(block))


def _parse_message(name: str, block: list[str], source: str, line: int) -> MessageSpec:
    if not block:
        raise GrammarError(f"line {line}: empty message CCF block")
    header = block[0]
    match = re.search(r"Diameter Header:\s*(\d+)([^>]*)>", header)
    if match is None:
        raise GrammarError(f"line {line}: missing Diameter Header in message CCF")
    code = int(match.group(1))
    tokens = [token.strip() for token in match.group(2).split(",") if token.strip()]
    kind = "Request" if "REQ" in tokens else "Error" if "ERR" in tokens else "Answer"
    application_ids = [int(token) for token in tokens if token.isdigit()]
    application_id = application_ids[-1] if application_ids else None
    proxiable = "PXY" in tokens
    name_match = re.match(r"<\s*([^>]+?)\s*>", header)
    full_name = name_match.group(1).strip() if name_match is not None else None
    return MessageSpec(
        name, code, application_id, kind, _parse_ccf_fields(block[1:], line + 1), source, line, full_name=full_name,
        proxiable=proxiable,
    )


def parse_source(path: pathlib.Path) -> Grammar:
    lines = path.read_text(encoding="utf-8").splitlines()
    avps: list[AvpSpec] = []
    groups: list[GroupSpec] = []
    messages: list[MessageSpec] = []
    index = 0
    while index < len(lines):
        stripped = lines[index].strip()
        if stripped.startswith("### Message "):
            name = stripped[len("### Message ") :].strip()
            line = index + 1
            index += 1
            if index == len(lines) or not lines[index].strip().startswith("Source:"):
                raise GrammarError(f"{path}:{line}: message block has no Source line")
            source = lines[index].split("Source:", 1)[1].strip()
            _check_source(source, f"{path}:{index + 1}")
            index += 1
            has_application_override = False
            application_override: int | None = None
            full_name: str | None = None
            interface_specs: list[str] = []
            while index < len(lines) and not lines[index].strip().startswith("\x60\x60\x60"):
                metadata = lines[index].strip()
                if metadata.startswith("Application-Id:"):
                    value = metadata.split(":", 1)[1].strip()
                    has_application_override = True
                    application_override = None if value.lower() == "any" else int(value)
                elif metadata.startswith("Interface:"):
                    interface_specs.append(metadata.split(":", 1)[1].strip())
                elif metadata.startswith("Full-Name:"):
                    full_name = metadata.split(":", 1)[1].strip()
                elif metadata:
                    raise GrammarError(f"{path}:{index + 1}: unknown message metadata {metadata}")
                index += 1
            block, index = _read_fenced_block(lines, index)
            message = _parse_message(name, block, source, line)
            if full_name is not None:
                message = dataclasses.replace(message, full_name=full_name)
            if has_application_override:
                if message.application_id is not None and message.application_id != application_override:
                    raise GrammarError(f"{path}:{line}: Application-Id metadata conflicts with CCF")
                message = dataclasses.replace(message, application_id=application_override)
            if not has_application_override and message.application_id is None:
                raise GrammarError(f"{path}:{line}: message has no application id")
            bindings: list[MessageBinding] = []
            for spec in interface_specs:
                if "=" in spec:
                    interface, raw = (part.strip() for part in spec.split("=", 1))
                    binding_app = None if raw.lower() == "any" else int(raw)
                else:
                    interface, binding_app = spec.strip(), message.application_id
                if not interface:
                    raise GrammarError(f"{path}:{line}: message has empty Interface metadata")
                bindings.append(MessageBinding(interface, binding_app))
            if not bindings:
                if source.startswith("RFC 6733 "):
                    default_interface = "common" if message.application_id == 0 else "any"
                    bindings.append(MessageBinding(default_interface, message.application_id))
                else:
                    raise GrammarError(f"{path}:{line}: message {name} has no Interface metadata")
            message = dataclasses.replace(message, bindings=tuple(bindings))
            messages.append(message)
            continue
        if stripped.startswith("### Group "):
            name = stripped[len("### Group ") :].strip()
            line = index + 1
            index += 1
            if index == len(lines) or not lines[index].strip().startswith("Source:"):
                raise GrammarError(f"{path}:{line}: group block has no Source line")
            source = lines[index].split("Source:", 1)[1].strip()
            _check_source(source, f"{path}:{index + 1}")
            index += 1
            block, index = _read_fenced_block(lines, index)
            groups.append(GroupSpec(name, _parse_ccf_fields(block, line + 1), source, line))
            continue
        if stripped == "### AVP catalog":
            index += 1
            while index < len(lines) and not lines[index].lstrip().startswith("| Name |"):
                index += 1
            if index == len(lines):
                raise GrammarError(f"{path}: AVP catalog table missing")
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                row_line = index + 1
                cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                if len(cells) != 9:
                    raise GrammarError(f"{path}:{row_line}: AVP catalog row must have nine columns")
                name, code, vendor, wire_type, must, may, should_not, must_not, source = cells
                _check_source(source, f"{path}:{row_line}")
                avps.append(AvpSpec(name, int(code), int(vendor), wire_type, must, may, should_not, must_not, source, row_line))
                index += 1
            continue
        index += 1
    return Grammar(tuple(avps), tuple(groups), tuple(messages))


def load_enumerations(path: pathlib.Path) -> tuple[EnumSpec, ...]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise GrammarError(f"{path}: cannot read enum catalog: {error}") from error
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise GrammarError(f"{path}: enum catalog must have schema 1")
    entries = payload.get("enums")
    if not isinstance(entries, dict):
        raise GrammarError(f"{path}: enum catalog has no 'enums' object")
    result: list[EnumSpec] = []
    for avp_name in sorted(entries):
        entry = entries[avp_name]
        if not isinstance(entry, dict):
            raise GrammarError(f"{path}: enum {avp_name} must be an object")
        source = entry.get("source")
        if not isinstance(source, str):
            raise GrammarError(f"{path}: enum {avp_name} has no source")
        _check_source(source, f"{path}: enum {avp_name}")
        raw_members = entry.get("members")
        is_open = entry.get("open", False)
        if not isinstance(is_open, bool):
            raise GrammarError(f"{path}: enum {avp_name} has non-boolean open flag")
        if not isinstance(raw_members, list) or (not raw_members and not is_open):
            raise GrammarError(f"{path}: enum {avp_name} must list at least one member unless open")
        members: list[EnumMemberSpec] = []
        for raw in raw_members:
            if not isinstance(raw, dict):
                raise GrammarError(f"{path}: enum {avp_name} member must be an object")
            name = raw.get("name")
            value = raw.get("value")
            label = raw.get("label")
            if not isinstance(name, str) or not isinstance(label, str) or type(value) is not int:
                raise GrammarError(f"{path}: enum {avp_name} member needs name, integer value and label")
            members.append(EnumMemberSpec(name, value, label))
        result.append(EnumSpec(avp_name, source, tuple(members), is_open))
    return tuple(result)



def load_flags(path: pathlib.Path) -> tuple[FlagSpec, ...]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise GrammarError(f"{path}: cannot read flag catalog: {error}") from error
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise GrammarError(f"{path}: flag catalog must have schema 1")
    entries = payload.get("flags")
    if not isinstance(entries, dict):
        raise GrammarError(f"{path}: flag catalog has no 'flags' object")
    result: list[FlagSpec] = []
    for avp_name in sorted(entries):
        entry = entries[avp_name]
        if not isinstance(entry, dict):
            raise GrammarError(f"{path}: flag {avp_name} must be an object")
        source = entry.get("source")
        if not isinstance(source, str):
            raise GrammarError(f"{path}: flag {avp_name} has no source")
        _check_source(source, f"{path}: flag {avp_name}")
        raw_bits = entry.get("bits")
        if not isinstance(raw_bits, list) or not raw_bits:
            raise GrammarError(f"{path}: flag {avp_name} has no bits")
        bits: list[FlagBitSpec] = []
        for raw in raw_bits:
            if not isinstance(raw, dict):
                raise GrammarError(f"{path}: flag {avp_name} bit must be an object")
            bit = raw.get("bit")
            name = raw.get("name")
            label = raw.get("label")
            if type(bit) is not int or not isinstance(name, str) or not isinstance(label, str):
                raise GrammarError(f"{path}: flag {avp_name} bit needs integer bit, name and label")
            bits.append(FlagBitSpec(bit, name, label))
        result.append(FlagSpec(avp_name, source, tuple(bits)))
    return tuple(result)


def combine_grammars(grammars: list[Grammar]) -> Grammar:
    return Grammar(
        tuple(avp for grammar in grammars for avp in grammar.avps),
        tuple(group for grammar in grammars for group in grammar.groups),
        tuple(message for grammar in grammars for message in grammar.messages),
    )


def load_registries(paths: list[pathlib.Path]) -> list[dict]:
    registries: list[dict] = []
    for path in paths:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise GrammarError(f"{path}: cannot read registry: {error}") from error
        if not isinstance(payload, dict) or payload.get("schema") != 1:
            raise GrammarError(f"{path}: registry must have schema 1")
        registries.append(payload)
    return registries


def registry_issues(grammar: Grammar, registries: list[dict]) -> list[str]:
    avps = {(entry["vendor"], entry["code"]): entry for registry in registries for entry in registry.get("avpCodes", [])}
    apps = {entry["value"] for registry in registries for entry in registry.get("applicationIds", [])}
    commands = {entry["value"] for registry in registries for entry in registry.get("commandCodes", [])}
    issues: list[str] = []
    for avp in grammar.avps:
        entry = avps.get((avp.vendor, avp.code))
        if entry is None:
            issues.append(f"{avp.name}: ({avp.vendor}, {avp.code}) is not in a registry")
        elif (entry.get("name") != avp.name and avp.name not in entry.get("aliases", [])) or entry.get("dataType") != avp.wire_type:
            issues.append(f"{avp.name}: registry says {entry.get('name')} / {entry.get('dataType')}")
    for message in grammar.messages:
        for binding in message.bindings:
            if binding.application_id is not None and binding.application_id not in apps:
                issues.append(f"{message.name}: application id {binding.application_id} is not in a registry")
        if message.code not in commands:
            issues.append(f"{message.name}: command code {message.code} is not in a registry")
    return issues


def _rule_letters(value: str, where: str) -> set[str]:
    letters = set(value.replace(",", " ").split())
    expanded = {char for token in letters for char in token}
    unknown = expanded - set("MVP")
    if unknown or any(not token for token in letters):
        raise GrammarError(f"{where}: unsupported AVP flag letters: {value!r}")
    return expanded


def _flag_expression(bits: int) -> str:
    parts: list[str] = []
    if bits & 0x40:
        parts.append("AvpFlag::Mandatory")
    if bits & 0x20:
        parts.append("AvpFlag::Protected")
    return " | ".join(parts) if parts else "AvpFlag::None"


def _flag_arguments(avp: AvpSpec, where: str) -> tuple[str, str]:
    must = _rule_letters(avp.must, f"{where} Must")
    may = _rule_letters(avp.may, f"{where} May")
    should_not = _rule_letters(avp.should_not, f"{where} Should not")
    must_not = _rule_letters(avp.must_not, f"{where} Must not")
    categories = [must, may, should_not, must_not]
    for index, category in enumerate(categories):
        if category & set().union(*(other for i, other in enumerate(categories) if i != index)):
            raise GrammarError(f"{where}: AVP flag appears in more than one rule column")
    flag_bits = (0x40 if "M" in must else 0) | (0x20 if "P" in must else 0)
    mask_bits = flag_bits | ((0x40 if "M" in must_not else 0) | (0x20 if "P" in must_not else 0))
    return _flag_expression(flag_bits), _flag_expression(mask_bits)

def validate(grammar: Grammar, source_label: str) -> tuple[list[AvpSpec], tuple[str, ...]]:
    avps = list(grammar.avps)
    by_name: dict[str, AvpSpec] = {}
    by_key: dict[tuple[int, int], AvpSpec] = {}
    for avp in avps:
        if avp.name in by_name:
            raise GrammarError(f"{source_label}:{avp.line}: duplicate AVP name {avp.name} (also line {by_name[avp.name].line})")
        key = (avp.vendor, avp.code)
        if key in by_key:
            raise GrammarError(f"{source_label}:{avp.line}: duplicate AVP code/vendor {key} (also line {by_key[key].line})")
        by_name[avp.name] = avp
        by_key[key] = avp
        _flag_arguments(avp, f"{source_label}:{avp.line}")
        if avp.wire_type not in PRIMITIVE_TYPES and avp.wire_type not in ("Grouped", "Enumerated"):
            raise GrammarError(f"{source_label}:{avp.line}: unknown AVP wire type {avp.wire_type}")
    groups = {group.name: group for group in grammar.groups}
    for name in groups:
        if name not in by_name or by_name[name].wire_type != "Grouped":
            raise GrammarError(f"{source_label}: group {name} is not a Grouped AVP definition")
    for avp in avps:
        if avp.wire_type == "Grouped" and avp.name not in groups:
            raise GrammarError(f"{source_label}:{avp.line}: Grouped AVP has no member definition: {avp.name}")
    for group in grammar.groups:
        for index, field in enumerate(group.fields):
            if field.name == "AVP":
                if field.qualifier != "repeated" or index != len(group.fields) - 1:
                    raise GrammarError(f"{source_label}:{field.line}: wildcard AVP must be the last repeated field")
                continue
            if field.name not in by_name:
                raise GrammarError(f"{source_label}:{field.line}: unknown AVP reference {field.name} in group {group.name}")
    seen_keys: dict[tuple[int | None, int, str], MessageSpec] = {}
    seen_names: dict[tuple[str, str], MessageSpec] = {}
    for message in grammar.messages:
        if not message.full_name or not message.full_name.strip():
            raise GrammarError(f"{source_label}:{message.line}: message {message.name} has no full name")
        for binding in message.bindings:
            key = (binding.application_id, message.code, message.kind)
            if key in seen_keys:
                raise GrammarError(f"{source_label}:{message.line}: duplicate message key {key} (also line {seen_keys[key].line})")
            seen_keys[key] = message
            name_key = (binding.interface, pascal(message.full_name))
            if name_key in seen_names:
                raise GrammarError(f"{source_label}:{message.line}: duplicate interface message {name_key}")
            seen_names[name_key] = message
        for index, field in enumerate(message.fields):
            if field.name == "AVP":
                if field.qualifier != "repeated" or index != len(message.fields) - 1:
                    raise GrammarError(f"{source_label}:{field.line}: wildcard AVP must be the last repeated field")
                continue
            if field.name not in by_name:
                raise GrammarError(f"{source_label}:{field.line}: unknown AVP reference {field.name} in message {message.name}")
    enumerated_names = {avp.name for avp in avps if avp.wire_type == "Enumerated"}
    enums_by_name: dict[str, EnumSpec] = {}
    for enumeration in grammar.enumerations:
        if enumeration.name in enums_by_name:
            raise GrammarError(f"{source_label}: duplicate enum catalog entry {enumeration.name}")
        avp = by_name.get(enumeration.name)
        if avp is None:
            raise GrammarError(f"{source_label}: enum catalog names unknown AVP {enumeration.name}")
        if avp.wire_type not in ("Enumerated", "Unsigned32"):
            raise GrammarError(f"{source_label}: enum catalog entry {enumeration.name} is not an Enumerated or Unsigned32 AVP")
        _check_source(enumeration.source, f"{source_label}: enum {enumeration.name}")
        if not enumeration.members and not enumeration.open:
            raise GrammarError(f"{source_label}: enum {enumeration.name} has no values")
        member_names: set[str] = set()
        member_values: set[int] = set()
        for member in enumeration.members:
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", member.name) is None:
                raise GrammarError(f"{source_label}: enum {enumeration.name} has invalid member name {member.name!r}")
            if member.value < 0 or member.value > 0xFFFFFFFF:
                raise GrammarError(f"{source_label}: enum {enumeration.name} member {member.name} is outside uint32")
            if member.name in member_names:
                raise GrammarError(f"{source_label}: enum {enumeration.name} has duplicate member {member.name}")
            if member.value in member_values:
                raise GrammarError(f"{source_label}: enum {enumeration.name} has duplicate value {member.value}")
            if not member.label:
                raise GrammarError(f"{source_label}: enum {enumeration.name} member {member.name} has no label")
            member_names.add(member.name)
            member_values.add(member.value)
        enums_by_name[enumeration.name] = enumeration
    missing_enums = sorted(enumerated_names - set(enums_by_name))
    if missing_enums:
        raise GrammarError(f"{source_label}: Enumerated AVPs missing from enum catalog: {', '.join(missing_enums)}")
    flags_by_name: dict[str, FlagSpec] = {}
    for flag in grammar.flags:
        if flag.name in flags_by_name:
            raise GrammarError(f"{source_label}: duplicate flag catalog entry {flag.name}")
        avp = by_name.get(flag.name)
        if avp is None:
            raise GrammarError(f"{source_label}: flag catalog names unknown AVP {flag.name}")
        if avp.wire_type not in ("Unsigned32", "Unsigned64"):
            raise GrammarError(f"{source_label}: flag catalog entry {flag.name} is not an Unsigned32/Unsigned64 AVP")
        _check_source(flag.source, f"{source_label}: flag {flag.name}")
        if not flag.bits:
            raise GrammarError(f"{source_label}: flag {flag.name} has no bits")
        width = 32 if avp.wire_type == "Unsigned32" else 64
        bit_names: set[str] = set()
        bit_values: set[int] = set()
        for bit in flag.bits:
            if bit.bit < 0 or bit.bit >= width:
                raise GrammarError(f"{source_label}: flag {flag.name} bit {bit.bit} is outside uint{width}")
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", bit.name) is None or bit.name in CPP_KEYWORDS:
                raise GrammarError(f"{source_label}: flag {flag.name} has invalid member name {bit.name!r}")
            if bit.name in bit_names:
                raise GrammarError(f"{source_label}: flag {flag.name} has duplicate member {bit.name}")
            if bit.bit in bit_values:
                raise GrammarError(f"{source_label}: flag {flag.name} has duplicate bit {bit.bit}")
            if not bit.label.strip():
                raise GrammarError(f"{source_label}: flag {flag.name} member {bit.name} has no label")
            bit_names.add(bit.name)
            bit_values.add(bit.bit)
        flags_by_name[flag.name] = flag
        if flag.name in enums_by_name:
            raise GrammarError(f"{source_label}: AVP {flag.name} has both enum and bitmask catalogs")
    flagged_avps = {
        avp.name for avp in avps if avp.name.endswith("-Flags") and avp.wire_type in ("Unsigned32", "Unsigned64")
    }
    missing_flags = sorted(flagged_avps - set(flags_by_name))
    if missing_flags:
        raise GrammarError(f"{source_label}: flag AVPs missing from flag catalog: {', '.join(missing_flags)}")
    state: dict[str, int] = {}
    stack: list[str] = []
    order: list[str] = []

    def visit(name: str) -> None:
        state[name] = 1
        stack.append(name)
        for field in groups[name].fields:
            if field.name == "AVP":
                continue
            if by_name[field.name].wire_type == "Grouped":
                if state.get(field.name) == 1:
                    cycle_start = stack.index(field.name)
                    raise GrammarError(f"{source_label}:{field.line}: grouped AVP cycle: {' -> '.join(stack[cycle_start:] + [field.name])}")
                if state.get(field.name, 0) == 0:
                    visit(field.name)
        stack.pop()
        state[name] = 2
        order.append(name)

    for name in sorted(groups):
        if state.get(name, 0) == 0:
            visit(name)
    return avps, tuple(order)


def pascal(name: str) -> str:
    parts = [part for part in re.split(r"[^A-Za-z0-9]+", name) if part]
    result = "".join(part[:1].upper() + part[1:].lower() for part in parts)
    if not result:
        result = "Avp"
    if result[0].isdigit():
        result = "Avp" + result
    return result


def camel(name: str) -> str:
    value = pascal(name)
    return value[:1].lower() + value[1:]


def avp_name(name: str) -> str:
    return pascal(name) + "Avp"


def data_name(name: str) -> str:
    return pascal(name) + "Data"


CPP_KEYWORDS = {"alignas", "alignof", "asm", "auto", "bool", "break", "case", "catch", "char", "class", "const", "consteval", "constexpr", "constinit", "const_cast", "continue", "co_await", "co_return", "co_yield", "decltype", "default", "delete", "do", "double", "dynamic_cast", "else", "enum", "explicit", "export", "extern", "false", "float", "for", "friend", "goto", "if", "inline", "int", "long", "mutable", "namespace", "new", "noexcept", "nullptr", "operator", "private", "protected", "public", "register", "reinterpret_cast", "requires", "return", "short", "signed", "sizeof", "static", "static_assert", "static_cast", "struct", "switch", "template", "this", "thread_local", "throw", "true", "try", "typedef", "typeid", "typename", "union", "unsigned", "using", "virtual", "void", "volatile", "wchar_t", "while"}


def field_identifier(name: str) -> str:
    value = camel(name)
    return value + "Avp" if value in CPP_KEYWORDS else value


def _field_declaration(field: FieldSpec, wildcard_name: str = "extraAvps") -> str:
    if field.name == "AVP":
        maximum = "std::numeric_limits<std::size_t>::max()" if field.max_count is None else f"{field.max_count}"
        return f"Repeated<RawAvp, {field.min_count}, {maximum}> {wildcard_name};"
    argument = avp_name(field.name)
    if field.qualifier == "required":
        return f"Required<{argument}> {field_identifier(field.name)};"
    if field.qualifier == "optional":
        return f"Optional<{argument}> {field_identifier(field.name)};"
    maximum = "std::numeric_limits<std::size_t>::max()" if field.max_count is None else f"{field.max_count}"
    return f"Repeated<{argument}, {field.min_count}, {maximum}> {field_identifier(field.name)};"


def _header_guard(relative: pathlib.Path) -> str:
    parts = relative.with_suffix("").parts[1:]
    return "FASTDIAM_" + "_".join(part.upper() for part in parts) + "_HPP"


def _source_slug(source: str, where: str) -> str:
    if source.startswith("RFC 6733 "):
        return "rfc6733"
    if source.startswith("RFC 7944 "):
        return "rfc7944"
    if source.startswith("RFC 7683 "):
        return "rfc7683"
    if source.startswith("RFC 8581 "):
        return "rfc8581"
    if source.startswith("RFC 8583 "):
        return "rfc8583"
    if source.startswith("RFC 5447 "):
        return "rfc5447"
    if source.startswith("RFC 5777 "):
        return "rfc5777"
    if source.startswith("RFC 4004 "):
        return "rfc4004"
    if source.startswith("RFC 5778 "):
        return "rfc5778"
    if source.startswith("RFC 4006 "):
        return "rfc4006"
    if source.startswith("RFC 5580 "):
        return "rfc5580"
    if source.startswith("RFC 4005 "):
        return "rfc4005"
    if source.startswith("RFC 4072 "):
        return "rfc4072"
    if source.startswith("RFC 6942 "):
        return "rfc6942"
    if source.startswith("RFC 6734 "):
        return "rfc6734"
    if source.startswith("RFC 5779 "):
        return "rfc5779"
    if source.startswith("ETSI ES 283 034 "):
        return "es283034"
    if source.startswith("3GPP TS 29.272 "):
        return "ts29272"
    if source.startswith("3GPP TS 29.109 "):
        return "ts29109"
    if source.startswith("3GPP TS 29.173 "):
        return "ts29173"
    if source.startswith("3GPP TS 29.061 "):
        return "ts29061"
    if source.startswith("3GPP TS 29.128 "):
        return "ts29128"
    if source.startswith("3GPP TS 29.336 "):
        return "ts29336"
    if source.startswith("3GPP TS 29.273 "):
        return "ts29273"
    if source.startswith("3GPP TS 29.214 "):
        return "ts29214"
    if source.startswith("3GPP TS 29.329 "):
        return "ts29329"
    if source.startswith("3GPP TS 29.338 "):
        return "ts29338"
    if source.startswith("3GPP TS 32.299 "):
        return "ts32299"
    if source.startswith("3GPP TS 29.212 "):
        return "ts29212"
    if source.startswith("3GPP TS 29.229 "):
        return "ts29229"
    if source.startswith("3GPP TS 29.344 "):
        return "ts29344"
    raise GrammarError(f"{where}: unsupported source for generated layout: {source}")


def _source_family(source: str, where: str) -> str:
    if source.startswith("RFC "):
        return "ietf"
    if source.startswith("3GPP TS "):
        return "3gpp"
    if source.startswith("ETSI ES 283 034 "):
        return "etsi"
    raise GrammarError(f"{where}: unsupported source family for generated layout: {source}")


def _avp_output_path(avp: AvpSpec) -> pathlib.Path:
    return pathlib.Path("fastdiam/avps") / _source_family(avp.source, avp.name) / (_source_slug(avp.source, avp.name) + ".hpp")


def _message_data_output_path(message: MessageSpec) -> pathlib.Path:
    return pathlib.Path("fastdiam/avps") / _source_family(message.source, message.name) / (_source_slug(message.source, message.name) + ".hpp")


def _message_output_path(message: MessageSpec, interface: str) -> pathlib.Path:
    return pathlib.Path("fastdiam/messages") / _source_family(message.source, message.name) / interface / (camel(message.name) + ".hpp")


def _output_path(relative: pathlib.Path, out: pathlib.Path) -> pathlib.Path:
    return out / relative


def _avp_dependencies(field_names: list[str],
                      avps_by_name: dict[str, AvpSpec],
                      groups_by_name: dict[str, GroupSpec],
                      avp_target: dict[str, pathlib.Path],
                      own_target: pathlib.Path | None = None) -> set[pathlib.Path]:
    pending = [name for name in field_names if name != "AVP"]
    visited: set[str] = set()
    targets: set[pathlib.Path] = set()
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        targets.add(avp_target[name])
        avp = avps_by_name[name]
        if avp.wire_type == "Grouped" and (own_target is None or avp_target[name] == own_target):
            pending.extend(field.name for field in groups_by_name[name].fields if field.name != "AVP")
    return targets


def _open_generated_file(relative: pathlib.Path,
                         source_label: str,
                         includes: list[str],
                         interface: str | None = None, *, open_namespace: bool = True) -> list[str]:
    guard = _header_guard(relative)
    out: list[str] = [
        "// Generated by the fastDiam grammar generator from reviewed grammar sources.",
        "// Do not edit manually.",
        "",
        "#ifndef " + guard,
        "#define " + guard,
        "",
    ]
    out.extend(includes)
    if open_namespace:
        namespace = "fastdiam" if interface is None else f"fastdiam::{interface}"
        out.extend(["", f"namespace {namespace}", "{"])
    else:
        out.append("")
    return out


def _message_avp_output_path(message: MessageSpec, interface: str) -> pathlib.Path:
    return pathlib.Path("fastdiam/avps") / _source_family(message.source, message.name) / interface / (camel(message.name) + ".hpp")


def unused_avps(grammar: Grammar) -> tuple[str, ...]:
    avps = {avp.name: avp for avp in grammar.avps}
    groups = {group.name: group for group in grammar.groups}
    reachable: set[str] = set()
    for message in grammar.messages:
        pending = [field.name for field in message.fields if field.name != "AVP"]
        while pending:
            name = pending.pop()
            if name in reachable:
                continue
            reachable.add(name)
            if avps[name].wire_type == "Grouped":
                pending.extend(field.name for field in groups[name].fields if field.name != "AVP")
    return tuple(sorted(avp.name for avp in grammar.avps if avp.name not in reachable))


def _avp_usage_targets(
    grammar: Grammar,
) -> tuple[dict[str, pathlib.Path], set[pathlib.Path], set[pathlib.Path], set[pathlib.Path]]:
    avps = {avp.name: avp for avp in grammar.avps}
    groups = {group.name: group for group in grammar.groups}
    usage: dict[str, set[pathlib.Path]] = {avp.name: set() for avp in grammar.avps}
    message_targets: set[pathlib.Path] = set()
    app_common_targets: set[pathlib.Path] = set()
    for message in grammar.messages:
        reached: set[str] = set()
        pending = [field.name for field in message.fields if field.name != "AVP"]
        while pending:
            name = pending.pop()
            if name in reached:
                continue
            reached.add(name)
            avp = avps[name]
            if avp.wire_type == "Grouped":
                pending.extend(field.name for field in groups[name].fields if field.name != "AVP")
        for binding in message.bindings:
            local_target = _message_avp_output_path(message, binding.interface)
            message_targets.add(local_target)
            app_common_targets.add(local_target.parent / "common.hpp")
            for name in reached:
                usage[name].add(local_target)
    base_target = pathlib.Path("fastdiam/avps/common.hpp")
    families = {_source_family(avp.source, avp.name) for avp in grammar.avps}
    families.update(target.parts[2] for target in message_targets)
    domain_targets = {pathlib.Path("fastdiam/avps") / family / "common.hpp" for family in families}
    targets: dict[str, pathlib.Path] = {}
    for avp in grammar.avps:
        targets_used = usage[avp.name]
        if len(targets_used) == 1:
            targets[avp.name] = next(iter(targets_used))
        elif targets_used:
            scopes = {(target.parts[2], target.parts[3]) for target in targets_used}
            families_used = {target.parts[2] for target in targets_used}
            if len(scopes) == 1:
                family, interface = next(iter(scopes))
                targets[avp.name] = pathlib.Path("fastdiam/avps") / family / interface / "common.hpp"
            elif len(families_used) == 1:
                family = next(iter(families_used))
                targets[avp.name] = pathlib.Path("fastdiam/avps") / family / "common.hpp"
            else:
                targets[avp.name] = base_target
        else:
            family = _source_family(avp.source, avp.name)
            targets[avp.name] = pathlib.Path("fastdiam/avps") / family / "common.hpp"
    return targets, message_targets, app_common_targets, domain_targets


def _avp_header_parent(target: pathlib.Path, base_target: pathlib.Path) -> pathlib.Path | None:
    if target == base_target:
        return None
    if target.name != "common.hpp":
        return target.parent / "common.hpp"
    if len(target.parts) == 4:
        return base_target
    return pathlib.Path(*target.parts[:3]) / "common.hpp"


def generate_files(grammar: Grammar, source_label: str) -> dict[pathlib.Path, str]:
    avps = {avp.name: avp for avp in grammar.avps}
    groups = {group.name: group for group in grammar.groups}
    group_order = validate(grammar, source_label)[1]
    enum_values = {enumeration.name: enumeration.members for enumeration in grammar.enumerations}
    flag_specs = {flag.name: flag for flag in grammar.flags}
    avp_target, message_avp_targets, app_common_targets, domain_common_targets = _avp_usage_targets(grammar)
    unused = set(unused_avps(grammar))
    avp_target = {name: target for name, target in avp_target.items() if name not in unused}
    base_target = pathlib.Path("fastdiam/avps/common.hpp")
    avp_targets = set(avp_target.values()) | message_avp_targets | app_common_targets | domain_common_targets | {base_target}

    outputs: dict[pathlib.Path, list[str]] = {}

    for target in sorted(avp_targets, key=lambda value: value.as_posix()):
        file_avps = [avp for avp in grammar.avps if avp_target.get(avp.name) == target]
        enums = sorted((avp for avp in file_avps if avp.name in enum_values), key=lambda a: pascal(a.name))
        primitives = sorted(
            (avp for avp in file_avps if avp.wire_type not in ("Grouped", "Enumerated") and avp.name not in enum_values),
            key=lambda a: pascal(a.name),
        )
        dependency_fields = [avp.name for avp in file_avps]
        dependencies = _avp_dependencies(dependency_fields, avps, groups, avp_target, target)
        dependencies.discard(target)
        parent = _avp_header_parent(target, base_target)
        ancestors = {target}
        cursor = parent
        while cursor is not None:
            ancestors.add(cursor)
            cursor = _avp_header_parent(cursor, base_target)
        allowed = set(ancestors)
        if target in domain_common_targets:
            allowed.update(domain_common_targets)
        if not dependencies <= allowed:
            unexpected = ", ".join(sorted(path.as_posix() for path in dependencies - allowed))
            raise GrammarError(f"{source_label}: AVP dependency crosses scope level from {target}: {unexpected}")
        if not file_avps:
            composer_includes = []
            if parent is not None:
                composer_includes.append(f"#include <{parent.as_posix()}>")
            out = _open_generated_file(target, source_label, composer_includes, open_namespace=False)
            out.extend(["", "#endif", ""])
            outputs[target] = out
            continue
        includes = [
            "#include <cstddef>",
            "#include <cstdint>",
            "#include <limits>",
            "",
            "#include <fastdiam/core/avp.hpp>",
            "#include <fastdiam/core/wireTypes.hpp>",
        ]
        if any(avp.name in flag_specs for avp in file_avps):
            includes.append("#include <fastdiam/core/bitMask.hpp>")
        if parent is not None:
            includes.append(f"#include <{parent.as_posix()}>")
        includes.extend(
            f"#include <{dependency.as_posix()}>"
            for dependency in sorted(dependencies - ancestors, key=lambda value: value.as_posix())
        )
        out = _open_generated_file(target, source_label, includes)
        for avp in enums:
            out.extend([
                "// NOLINTNEXTLINE(performance-enum-size): matches the 32-bit wire enum",
                f"enum class {pascal(avp.name)} : std::uint32_t",
                "{",
            ])
            for member in enum_values[avp.name]:
                label = " ".join(member.label.split())
                out.append(f"    {member.name} = {member.value}, // {label}")
            out.extend(["};", ""])
        for avp in sorted((a for a in file_avps if a.name in flag_specs), key=lambda a: pascal(a.name)):
            flag = flag_specs[avp.name]
            underlying = "std::uint32_t" if avp.wire_type == "Unsigned32" else "std::uint64_t"
            one = "1U" if avp.wire_type == "Unsigned32" else "1ULL"
            out.extend([
                "// NOLINTNEXTLINE(performance-enum-size): matches the wire mask width",
                f"enum class {pascal(avp.name)} : {underlying}",
                "{",
            ])
            for bit in flag.bits:
                label = " ".join(bit.label.split())
                out.append(f"    {bit.name} = {one} << {bit.bit}, // {label}")
            out.extend(["};", ""])
        out.append("")
        for avp in primitives:
            must, mask = _flag_arguments(avp, avp.name)
            the_value_type = f"BitMask<{pascal(avp.name)}>" if avp.name in flag_specs else PRIMITIVE_TYPES[avp.wire_type]
            out.append(
                f"using {avp_name(avp.name)} = "
                f"Avp<{avp.code}, {avp.vendor}, {the_value_type}, {must}, {mask}>;"
            )
        for avp in enums:
            must, mask = _flag_arguments(avp, avp.name)
            out.append(
                f"using {avp_name(avp.name)} = "
                f"Avp<{avp.code}, {avp.vendor}, {pascal(avp.name)}, {must}, {mask}>;"
            )
        out.append("")
        for group_name in group_order:
            if avp_target.get(group_name) != target:
                continue
            group = groups[group_name]
            out.extend([f"struct {pascal(group_name)}", "{"])
            out.extend("    " + _field_declaration(field, "avps") for field in group.fields if field.name != "AVP")
            out.extend(["};", ""])
            must, mask = _flag_arguments(avps[group_name], group_name)
            out.append(
                f"using {avp_name(group_name)} = "
                f"Avp<{avps[group_name].code}, {avps[group_name].vendor}, {pascal(group_name)}, {must}, {mask}>;"
            )
            out.append("")
        out.extend(["}", "", "#endif", ""])
        outputs[target] = out

    messages_by_target: dict[pathlib.Path, list[tuple[MessageSpec, MessageBinding]]] = {}
    for message in grammar.messages:
        for binding in message.bindings:
            messages_by_target.setdefault(_message_output_path(message, binding.interface), []).append((message, binding))
    request_by_binding = {
        (binding.interface, binding.application_id, message.code): message
        for message in grammar.messages
        if message.kind == "Request"
        for binding in message.bindings
    }

    for target in sorted(messages_by_target, key=lambda value: value.as_posix()):
        file_entries = sorted(messages_by_target[target], key=lambda entry: pascal(entry[0].name))
        interface = file_entries[0][1].interface
        can_generate_errors = set(field.name for field in ERROR_ANSWER_FIELDS) <= set(avps)
        has_error_answers = can_generate_errors and any(
            message.kind == "Answer" and (binding.interface, binding.application_id, message.code) in request_by_binding
            for message, binding in file_entries
        )
        message_avp_headers = {_message_avp_output_path(message, binding.interface) for message, binding in file_entries}
        includes = [
            "#include <cstddef>",
            "#include <limits>",
            "",
            "#include <fastdiam/core/message.hpp>",
        ]
        includes.extend(f"#include <{target.as_posix()}>" for target in sorted(message_avp_headers, key=lambda value: value.as_posix()))
        if has_error_answers:
            includes.append("#include <fastdiam/messages/ietf/common/errorAnswerData.hpp>")
        out = _open_generated_file(target, source_label, includes, interface)
        for message, binding in file_entries:
            data_type = data_name(message.full_name)
            out.extend([f"struct {data_type}", "{"])
            out.extend("    " + _field_declaration(field) for field in message.fields if field.name != "AVP")
            out.extend(["};", ""])
            app_id = "AnyApplicationId" if binding.application_id is None else f"ApplicationId<{binding.application_id}>"
            out.append(
                f"using {pascal(message.full_name)} = "
                f"Message<{data_type}, {app_id}, {message.code}, MessageType::{message.kind}, "
                f"{str(message.proxiable).lower()}>;"
            )
            out.append("")
            if has_error_answers and message.kind == "Answer":
                error_name = pascal(message.full_name)
                if not error_name.endswith("Answer"):
                    raise GrammarError(f"{source_label}:{message.line}: Answer message name must end in Answer: {message.full_name}")
                error_type = error_name.removesuffix("Answer") + "Error"
                out.append(f"using {error_type} =")
                out.append(f"    Message<::fastdiam::common::ErrorAnswerData, {app_id}, {message.code}, MessageType::Error, true>;")
                out.append("")
        out.extend(["}", "", "#endif", ""])
        outputs[target] = out

    if any(message.kind == "Request" for message in grammar.messages) and set(
        field.name for field in ERROR_ANSWER_FIELDS
    ) <= set(avps):
        includes = [
            "#include <cstddef>",
            "#include <limits>",
            "",
            "#include <fastdiam/avps/common.hpp>",
            "#include <fastdiam/core/avp.hpp>",
        ]
        error_lines = _open_generated_file(ERROR_ANSWER_DATA_PATH, source_label, includes, "common")
        error_lines.extend(["struct ErrorAnswerData", "{"])
        error_lines.extend("    " + _field_declaration(field) for field in ERROR_ANSWER_FIELDS)
        error_lines.extend(["};", "", "}", "", "#endif", ""])
        outputs[ERROR_ANSWER_DATA_PATH] = error_lines

    return {relative: "\n".join(lines) for relative, lines in outputs.items()}


def _format_cpp(text: str, output_path: pathlib.Path) -> str:
    executable = shutil.which("clang-format")
    if executable is None:
        raise GrammarError("clang-format is required to format the generated header")
    result = subprocess.run(
        [executable, "--style=file", f"--assume-filename={output_path}"],
        input=text,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise GrammarError(f"clang-format failed: {result.stderr.strip()}")
    return result.stdout.replace("\r\n", "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    here = pathlib.Path(__file__).resolve().parent
    parser.add_argument("--source", type=pathlib.Path, action="append", help="grammar source; repeatable (default: all sources/*.md)")
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=here.parent / "fast-diam",
        help="repository root for fastdiam/... outputs",
    )
    parser.add_argument(
        "--enumerations",
        type=pathlib.Path,
        action="append",
        help="reviewed enum catalog; repeatable (default: all sources/*-enumerations.json)",
    )
    parser.add_argument(
        "--flags",
        type=pathlib.Path,
        action="append",
        help="reviewed bitmask flag catalog; repeatable (default: all sources/*-flags.json)",
    )
    parser.add_argument("--registry", type=pathlib.Path, action="append", help="JSON registry for reference validation")
    parser.add_argument("--strict-registry", action="store_true", help="fail on registry mismatches")
    parser.add_argument("--check", action="store_true", help="compare generated output with committed headers")
    args = parser.parse_args()
    try:
        source_paths = args.source or sorted((here / "sources").glob("*.md"))
        enum_paths = args.enumerations or sorted((here / "sources").glob("*-enumerations.json"))
        flag_paths = args.flags or sorted((here / "sources").glob("*-flags.json"))
        registry_paths = args.registry or sorted((here / "sources").glob("*-registry.json"))
        grammar = combine_grammars([parse_source(path) for path in source_paths])
        grammar = dataclasses.replace(
            grammar,
            enumerations=tuple(enum for path in enum_paths for enum in load_enumerations(path)),
            flags=tuple(flag for path in flag_paths for flag in load_flags(path)),
        )
        issues = registry_issues(grammar, load_registries(registry_paths))
        for issue in issues:
            print(f"registry warning: {issue}", file=sys.stderr)
        if issues and args.strict_registry:
            raise GrammarError(f"registry validation failed with {len(issues)} issue(s)")
        try:
            label = "generator/sources/*.md"
        except ValueError:
            label = "sources/*.md"
        generated = {
            relative: _format_cpp(text, _output_path(relative, args.out))
            for relative, text in generate_files(grammar, label).items()
        }
        for name in unused_avps(grammar):
            print(f"warning: unused AVP (not reachable from any message): {name}", file=sys.stderr)
    except GrammarError as error:
        print(f"grammar error: {error}", file=sys.stderr)
        return 1
    if args.check:
        differences = 0
        for relative, text in generated.items():
            path = _output_path(relative, args.out)
            try:
                current = path.read_text(encoding="utf-8")
            except FileNotFoundError:
                print(f"generated file is missing: {path}", file=sys.stderr)
                differences += 1
                continue
            if current != text:
                sys.stdout.writelines(
                    difflib.unified_diff(
                        current.splitlines(True),
                        text.splitlines(True),
                        fromfile=str(path),
                        tofile=str(path) + " (generated)",
                    )
                )
                differences += 1
        expected = {_output_path(relative, args.out).resolve() for relative in generated}
        actual = {
            path.resolve()
            for root in (args.out / "fastdiam" / "avps", args.out / "fastdiam" / "messages")
            if root.exists()
            for path in root.rglob("*.hpp")
            if path.is_file()
        }
        for extra in sorted(actual - expected, key=lambda value: value.as_posix()):
            print(f"unexpected generated header: {extra}", file=sys.stderr)
            differences += 1
        if differences:
            return 1
        print(f"up to date: {len(generated)} generated files under {args.out}")
        return 0
    for relative, text in generated.items():
        path = _output_path(relative, args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(generated)} generated files under {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
