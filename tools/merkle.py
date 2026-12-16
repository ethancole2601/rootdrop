#!/usr/bin/env python3
"""Rootdrop Merkle tree builder (Python standard library only).

Builds the exact tree the Rootdrop realm verifies on-chain:

    leaf = sha256("rootdrop/v1|<index>|<address>|<amountUgnot>")
    node = sha256(min(a, b) || max(a, b))          # sorted-pair hashing
    odd node at a level is promoted unchanged.

Usage:
    # allocations.csv rows: address,amount_ugnot   (header optional)
    python3 merkle.py allocations.csv
    python3 merkle.py allocations.csv --proof 3    # proof for index 3

Output is JSON: root, leaf_count, total_ugnot, and per-index proofs
(or a single proof with --proof). Paste `root` into CreateCampaign and
hand each recipient their index, amount, and proof for Claim.
"""

import csv
import hashlib
import json
import sys

DOMAIN = "rootdrop/v1"


def leaf_hash(index: int, address: str, amount: int) -> bytes:
    pre = f"{DOMAIN}|{index}|{address}|{amount}".encode()
    return hashlib.sha256(pre).digest()


def hash_pair(a: bytes, b: bytes) -> bytes:
    lo, hi = (a, b) if a.hex() <= b.hex() else (b, a)
    return hashlib.sha256(lo + hi).digest()


def build_levels(leaves: list[bytes]) -> list[list[bytes]]:
    if not leaves:
        raise ValueError("no allocations")
    levels = [leaves]
    while len(levels[-1]) > 1:
        cur = levels[-1]
        nxt = []
        for i in range(0, len(cur) - 1, 2):
            nxt.append(hash_pair(cur[i], cur[i + 1]))
        if len(cur) % 2 == 1:
            nxt.append(cur[-1])  # promote odd node unchanged
        levels.append(nxt)
    return levels


def proof_for(levels: list[list[bytes]], index: int) -> list[str]:
    proof = []
    idx = index
    for level in levels[:-1]:
        sibling = idx ^ 1
        if sibling < len(level):
            proof.append(level[sibling].hex())
        # else: this node was promoted; no sibling at this level
        idx //= 2
    return proof


def verify(root_hex: str, index: int, address: str, amount: int, proof: list[str]) -> bool:
    node = leaf_hash(index, address, amount)
    for sibling_hex in proof:
        node = hash_pair(node, bytes.fromhex(sibling_hex))
    return node.hex() == root_hex.lower()


def load_allocations(path: str) -> list[tuple[str, int]]:
    rows = []
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not row or row[0].strip().lower() == "address":
                continue
            address, amount = row[0].strip(), int(row[1])
            if not address.startswith("g1") or amount <= 0:
                raise ValueError(f"bad allocation row: {row}")
            rows.append((address, amount))
    if not rows:
        raise ValueError("no allocations in file")
    return rows


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    allocations = load_allocations(argv[1])
    leaves = [leaf_hash(i, a, amt) for i, (a, amt) in enumerate(allocations)]
    levels = build_levels(leaves)
    root = levels[-1][0].hex()

    # Self-check every proof before printing anything a creator will use.
    for i, (a, amt) in enumerate(allocations):
        assert verify(root, i, a, amt, proof_for(levels, i)), f"proof {i} failed self-check"

    if "--proof" in argv:
        i = int(argv[argv.index("--proof") + 1])
        a, amt = allocations[i]
        print(json.dumps({
            "index": i, "address": a, "amount_ugnot": amt,
            "root": root, "proof": proof_for(levels, i),
        }, indent=2))
        return 0

    print(json.dumps({
        "root": root,
        "leaf_count": len(allocations),
        "total_ugnot": sum(amt for _, amt in allocations),
        "claims": [
            {"index": i, "address": a, "amount_ugnot": amt,
             "proof": proof_for(levels, i)}
            for i, (a, amt) in enumerate(allocations)
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
