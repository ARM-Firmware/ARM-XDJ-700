# SPDX-License-Identifier: GPL-3.0
"""Candidate-bound SH4 ANLZ checks, including both independent deck caches."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_anlzfix as vx
import sh4emu

BASE = "8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9"
OLD = HERE.parent.parent/'phase310/safe/candidate_application.bin'
NEW = HERE.parent / "qa/arma/candidate_application.bin"
OUT = HERE.parent / "qa/tagtest/result.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def summarize_e2e(image):
    s = vx.e2e(image)
    return {k: len(v) if isinstance(v, (list, dict)) else v for k, v in s.items()}


def emit_requests():
    # Simulate one physical library per server. Numerical rekordbox IDs can
    # repeat on the other deck. Within one library both clients address the
    # same cached entry. The requester is not part of the track's identity.
    patterns = (
        ('2EX', 'EXT', '2EX', 'EXT', 'DAT', '2EX'),
        ('DAT', 'EXT', 'EXT', '2EX', 'DAT', '2EX'),
        ('EXT', 'DAT', '2EX', '2EX', 'EXT', 'DAT'),
        ('2EX', 'DAT', 'EXT', '2EX', 'EXT', 'DAT'),
    )
    for cycle in range(24):
        for step in range(6):
            for dest in (cycle & 1, 1 - (cycle & 1)):
                for peer in ((step + cycle) & 1, 1 - ((step + cycle) & 1)):
                    # Reuse the same tracks, alternate who asks first, sometimes
                    # request a different one mid-load, and evict beyond 4 slots.
                    track = 1 + ((cycle // 2 + (3 * peer if cycle % 3 else 0)) % 9)
                    yield dest, peer, track, patterns[(cycle + dest + peer) % 4][step]


def stress(image):
    servers = [vx.Cache(image), vx.Cache(image)]
    state = [Counter() for _ in servers]
    highwater = [0, 0]
    max_entries = [0, 0]
    transcript = hashlib.sha256()
    for dest, peer, track, ext in emit_requests():
        server = servers[dest]
        cpu = server.rig.c
        # The interpreter otherwise accumulates its execution budget and trace
        # over every call. No image, stack RAM, cache, heap or registers reset.
        cpu.trace.clear()
        cpu.steps = 0
        start = len(server.reads)
        r, keep = server.get(track, ext)
        assert keep and len(server.reads) == start + 1
        t, e, seen, own = server.reads[-1]
        assert (t, e) == (track, ext)
        assert bool(r) == seen, (r, seen)
        transcript.update(f"{dest} {peer} {track} {ext}\n".encode())
        counts = state[dest]
        counts['remote_requests' if peer else 'local_requests'] += 1
        counts['missing'] += int(not seen)
        counts['wrong'] += int(seen and not own)
        counts['reads'] += 1
        n = len(server.entries())
        max_entries[dest] = max(n, max_entries[dest])
        assert n <= 4
        owners = server.owned()
        freed = set(server.freed)
        assert not freed.intersection(owners), 'dangling buffer in live cache'
        assert all(len(slots) == 1 for slots in owners.values()), 'shared ownership'
        assert len(freed) == len(server.freed), 'double free'
        assert len(owners) <= 3*n
        highwater[dest] = max(highwater[dest], len(server.bufs.keys() - freed))
    result = []
    for i, server in enumerate(servers):
        c = dict(state[i])
        owned = server.owned()
        freed = set(server.freed)
        c.update(records=max_entries[i], reserved_tags=len(server.bufs),
                 owned_tags=len(owned), released_tags=len(server.bufs.keys() & freed),
                 lost_tags=len(server.bufs.keys() - freed - owned.keys()),
                 peak_outstanding_tags=highwater[i])
        assert c['reads'] == c['local_requests'] + c['remote_requests']
        assert c['local_requests'] == c['remote_requests'] == 144
        assert c['records'] == 4 and c['released_tags'] > 0
        result.append(c)
    return dict(servers=result, trace_sha256=transcript.hexdigest(),
                **{k: sum(s[k] for s in result) for k in ('reads','missing','wrong','lost_tags')})


def mutation_tests(image):
    tests = vx.mutants(image)
    assert len(tests) == 20
    results = []
    for name, addr, replacement in tests:
        assert vx.u16(image, addr) != replacement and 0x091c5d00 <= addr < 0x091c6000
        copy = bytearray(image)
        struct.pack_into('<H', copy, addr - vx.B, replacement)
        vx.total = vx.fails = 0
        vx.FAILS.clear()
        vx.QUIET = True
        reason = None
        try:
            vx.scenarios(bytes(copy))
            if vx.fails:
                reason = "failed check"
        except vx.EmuError as err:
            reason = str(err)[:100]
        assert reason, name
        results.append(dict(mutation=name, address=hex(addr), outcome=reason))
        print(f"mutation {len(results)}/20 rejected", flush=True)
    return results


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    for m in (vx, sh4emu):
        assert Path(m.__file__).resolve().parent == HERE
    old, candidate = OLD.read_bytes(), NEW.read_bytes()
    assert digest(old) == BASE and len(old) == len(candidate)
    assert vx.labels(old) == dict(ac_hit=vx.CHECK, ac_merge=vx.BACK)
    lab = NEW.with_name("LAB.json")
    if lab.exists():
        manifest = json.loads(lab.read_bytes())
        if 'app' in manifest:
            assert manifest['app'] == digest(candidate)
    vx.scenarios(candidate)
    assert not vx.fails, vx.FAILS[:3]
    checks = vx.total
    print(f"ANLZ SH4 {checks}/{checks}", flush=True)
    comparisons = {}
    for version, image in [('3.09', old), ('3.12', candidate)]:
        data = comparisons[version] = dict(e2e=summarize_e2e(image), alternating=stress(image))
        print(version, json.dumps(data), flush=True)
    before, after = comparisons.values()
    assert before['alternating']['trace_sha256'] == after['alternating']['trace_sha256']
    assert before['e2e']['bad'] and before['e2e']['leak']
    assert before['alternating']['missing'] and before['alternating']['lost_tags']
    assert not any(after['alternating'][k] for k in ('missing', 'wrong','lost_tags'))
    assert all(s['peak_outstanding_tags']<=12 for s in after['alternating']['servers'])
    assert not any(after['e2e'][k] for k in ('bad','leak','wrong','twice','dfree'))
    mutants = mutation_tests(candidate)
    assert OLD.read_bytes() == old and NEW.read_bytes() == candidate
    report = dict(baseline_sha256=BASE, candidate_sha256=digest(candidate),
                  checks=checks, passed=checks, failed=0, compared=comparisons,
                  mutations_rejected=len(mutants), mutations=mutants,
                  source_sha256={f.name: digest(f.read_bytes()) for f in sorted(HERE.glob("*.py"))},
                  software=True, hardware=False, result="OK",
                  scope=("SH4 cache code and synthetic tag data. Independent deck instances, "
                         "serialized requests including same numeric track IDs, mixed local and remote "
                         "clients. No physical mounts, network transport, timing or task contention."))
    OUT.parent.mkdir(exist_ok=True, parents=True)
    payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    if OUT.exists():
        assert OUT.read_bytes() == payload, 'previous report differs'
    else:
        OUT.write_bytes(payload)
    assert OUT.read_bytes() == payload
    print("OK", digest(candidate))


if __name__ == '__main__':
    main()
