#!/usr/bin/env python3
"""Extract and validate a two-component Pioneer XDJ firmware package.

This is an offline analysis tool. It does not connect to a player, write to
its memory, generate an update package, or change the input file.
"""

import argparse
import binascii
import hashlib
import json
from pathlib import Path
import re
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_input(path):
    original = path.read_bytes()
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            names = [n for n in archive.namelist() if n.upper().endswith('.UPD')]
            if len(names) != 1:
                raise ValueError('Expected exactly one UPD file inside the ZIP')
            return archive.read(names[0]), names[0], digest(original)
    return original, path.name, digest(original)


def components(data):
    match = re.match(rb'([0-9]+)\r\n([0-9]+)\r\n', data)
    if not match:
        raise ValueError('Expected two decimal component lengths with CRLF endings')
    sizes = [int(match[1]), int(match[2])]
    cursor = match.end()
    if cursor + sum(sizes) != len(data):
        raise ValueError('Component lengths do not account for the entire package')
    for size in sizes:
        component = data[cursor:cursor + size]
        cursor += size
        if len(component) < 34:
            raise ValueError('Component shorter than header plus checksum')
        yield component


def decode_component(component):
    stored = int.from_bytes(component[-2:], 'little')
    calculated = binascii.crc_hqx(component[:-2], 0)
    if stored != calculated:
        raise ValueError('Component CRC-16/XMODEM mismatch')
    header = component[:32]
    body = component[32:-2]
    lines = body.split(b'\r\n')
    if lines[-1] != b'':
        raise ValueError('Missing final record CRLF')
    lines.pop()
    records = []
    record_types = {}
    entries = []
    for line in lines:
        if not re.fullmatch(rb'S[0-9][0-9A-Fa-f]+', line):
            raise ValueError('Malformed S-record line')
        kind = int(chr(line[1]))
        raw = bytes.fromhex(line[2:].decode('ascii'))
        if len(raw) != raw[0] + 1 or sum(raw) % 256 != 255:
            raise ValueError('S-record length or checksum mismatch')
        record_types[str(kind)] = record_types.get(str(kind), 0) + 1
        if kind in (1, 2, 3):
            n = kind + 1
            address = int.from_bytes(raw[1:1 + n], 'big')
            records.append((address, raw[1 + n:-1]))
        elif kind in (7, 8, 9):
            entries.append(int.from_bytes(raw[1:-1], 'big'))
    if not records:
        raise ValueError('No data records in component')
    first = min(a for a, payload in records)
    end = max(a + len(payload) for a, payload in records)
    if end - first > 64 * 1024 * 1024:
        raise ValueError('Sparse image exceeds analysis limit')
    image = bytearray(end - first)
    previous = first
    gaps = []
    for address, payload in records:
        if address < previous:
            raise ValueError('Overlapping or out-of-order data records')
        if address > previous:
            gaps.append([previous, address])
        image[address - first:address - first + len(payload)] = payload
        previous = address + len(payload)
    # Verify byte preservation while parsing; no update file is produced.
    reconstructed_body = b'\r\n'.join(lines) + b'\r\n'
    if header + reconstructed_body + component[-2:] != component:
        raise ValueError('Component text did not round-trip exactly')
    label = header[12:16].decode('ascii').strip().lower()
    return bytes(image), {
        'label': label,
        'header_text': header.decode('ascii').replace('\x00', '\\0'),
        'header_hex': header.hex(),
        'component_size': len(component),
        'component_sha256': digest(component),
        'crc16_stored': f'{stored:04x}',
        'crc16_calculated': f'{calculated:04x}',
        'crc16_valid': True,
        'record_checksums_valid': True,
        'text_roundtrip_identical': True,
        'record_types': record_types,
        'data_record_count': len(records),
        'start_address': first,
        'end_address': end,
        'omitted_ranges': gaps,
        'entry_addresses': entries,
        'image_sha256': digest(image),
        'omitted_range_fill': 'zero; not an assertion about physical flash contents',
    }


def lzss_decode(source):
    history = bytearray(b' ' * 4096)
    write = 4078
    cursor = 0
    flags = 0
    result = bytearray()
    while cursor < len(source):
        flags >>= 1
        if flags & 0x100 == 0:
            flags = source[cursor] | 0xff00
            cursor += 1
        if flags & 1:
            if cursor >= len(source):
                raise ValueError('Incomplete final LZSS literal')
            value = source[cursor]
            cursor += 1
            result.append(value)
            history[write] = value
            write = (write + 1) & 4095
        else:
            if cursor + 2 > len(source):
                raise ValueError('Incomplete final LZSS back-reference')
            low, high = source[cursor:cursor + 2]
            cursor += 2
            read = low | ((high & 0xf0) << 4)
            count = (high & 0x0f) + 3
            for offset in range(count):
                value = history[(read + offset) & 4095]
                result.append(value)
                history[write] = value
                write = (write + 1) & 4095
        if len(result) > 64 * 1024 * 1024:
            raise ValueError('LZSS output exceeds analysis limit')
    return bytes(result)


def unpack(image, offset):
    if offset + 4 > len(image):
        raise ValueError('Packed header outside component')
    count = int.from_bytes(image[offset:offset + 4], 'little')
    end = offset + 4 + count
    if end + 2 > len(image):
        raise ValueError('Packed data or checksum outside component')
    expected = int.from_bytes(image[end:end + 2], 'little')
    actual = sum(image[offset:end]) & 65535
    if expected != actual:
        raise ValueError('Packed-region additive checksum mismatch')
    decoded = lzss_decode(image[offset + 4:end])
    return decoded, {
        'flash_offset': offset,
        'packed_bytes': count,
        'stored_checksum': f'{expected:04x}',
        'calculated_checksum': f'{actual:04x}',
        'checksum_valid': True,
        'lzss_input_consumed': True,
        'unpacked_bytes': len(decoded),
        'unpacked_sha256': digest(decoded),
        'decoder_seed': '4096 space bytes; initial write position 4078',
        'runtime_or_hardware_validated': False,
    }


def run(input_path, output_dir):
    data, member, input_sha = load_input(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        'input_filename': input_path.name,
        'input_sha256': input_sha,
        'upd_filename': member,
        'upd_size': len(data),
        'upd_sha256': digest(data),
        'input_modified': False,
        'generated_installable_firmware': False,
        'components': [],
        'packed_regions': [],
    }
    for component in components(data):
        image, info = decode_component(component)
        report['components'].append(info)
        filename = f"{info['label']}_flash.bin"
        (output_dir / filename).write_bytes(image)
        if info['label'] == 'main':
            if info['start_address'] != 0:
                raise ValueError('MAIN image does not start at address zero')
            for offset, label in ((0x10000, 'loader'), (0x40000, 'application')):
                decoded, packed = unpack(image, offset)
                packed['label'] = label
                filename = f'main_{label}_decoded.bin'
                (output_dir / filename).write_bytes(decoded)
                report['packed_regions'].append(packed)
    (output_dir / 'manifest.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('firmware', type=Path)
    cli.add_argument('--out', type=Path, default=Path('xdj-extracted'))
    args = cli.parse_args()
    result = run(args.firmware, args.out)
    print(json.dumps({
        'output': str(args.out.resolve()),
        'components': [c['label'] for c in result['components']],
        'packed_regions': [{k: p[k] for k in ('label', 'unpacked_bytes', 'checksum_valid')}
                           for p in result['packed_regions']],
        'generated_installable_firmware': False,
    }, indent=2))
