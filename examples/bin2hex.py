#!/usr/bin/env python3
"""Convert a CP/M .COM binary into Intel HEX for CP/M LOAD.COM."""

import argparse
from pathlib import Path


def intel_hex_record(address: int, record_type: int, data: bytes = b"") -> str:
    """Return one Intel HEX record, including its checksum."""
    fields = bytes((len(data), (address >> 8) & 0xFF, address & 0xFF, record_type)) + data
    checksum = (-sum(fields)) & 0xFF
    return ":" + (fields + bytes((checksum,))).hex().upper()


def convert(source: Path, destination: Path, start_address: int, record_size: int) -> None:
    binary = source.read_bytes()
    if not binary:
        raise ValueError("input file is empty")
    if start_address + len(binary) > 0x10000:
        raise ValueError("input does not fit in the 64 KiB address space from this start address")

    records = []
    for offset in range(0, len(binary), record_size):
        address = start_address + offset
        chunk = binary[offset : offset + record_size]
        records.append(intel_hex_record(address, 0x00, chunk))
    records.append(intel_hex_record(0, 0x01))
    destination.write_text("\n".join(records) + "\n", encoding="ascii")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a CP/M .COM binary to Intel HEX for the CP/M LOAD command."
    )
    parser.add_argument("input", type=Path, help="input .COM binary")
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        help="output .HEX file (default: input name with .HEX extension)",
    )
    parser.add_argument(
        "--address",
        type=lambda value: int(value, 0),
        default=0x0100,
        help="load address (default: 0x0100, the CP/M .COM address)",
    )
    parser.add_argument(
        "--record-size",
        type=int,
        default=16,
        help="data bytes per Intel HEX record (default: 16; range: 1-255)",
    )
    args = parser.parse_args()

    if not 0 <= args.address <= 0xFFFF:
        parser.error("--address must be between 0 and 0xFFFF")
    if not 1 <= args.record_size <= 255:
        parser.error("--record-size must be between 1 and 255")

    output = args.output or args.input.with_suffix(".HEX")
    try:
        convert(args.input, output, args.address, args.record_size)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
