"""Writes values as msgpack writes them, each in its shortest form.

Usage: main.py <msgpack-test-suite.json of github.com/kawanet/msgpack-test-suite>.
A line has the bytes of a value and those of its shortest form.
"""

import json
import os
import random
import struct
import sys

import msgpack

random.seed(4)
HERE = os.path.dirname(os.path.abspath(__file__))


def short(value):
    if isinstance(value, float):
        for code, form in ((b"\xca", ">f"), (b"\xcb", ">d")):
            try:
                packed = struct.pack(form, value)
            except OverflowError:
                continue
            back = struct.unpack(form, packed)[0]
            if struct.pack(">d", back) == struct.pack(">d", value):
                return code + packed
    if isinstance(value, list):
        return msgpack.Packer().pack_array_header(len(value)) + b"".join(map(short, value))
    if isinstance(value, dict):
        return msgpack.Packer().pack_map_header(len(value)) + b"".join(short(key) + short(item) for key, item in value.items())
    return msgpack.packb(value)


def anything(depth):
    kind = random.randrange(8 if depth == 0 else 11)
    if kind < 2:
        return random.choice([1, -1]) * random.getrandbits(random.choice([4, 5, 6, 7, 8, 15, 16, 31, 32, 33, 63]))
    if kind == 2:
        return random.choice([0.5, -0.0, 1.1, 3.4e38, 1e300, 5e-324, float("inf"), random.random(), random.getrandbits(64)])
    if kind == 3:
        return random.randbytes(random.choice([0, 3, 31, 32, 255, 256]))
    if kind < 6:
        return "".join(random.choice("abé€😀 ") for _ in range(random.randrange(30)))
    if kind == 6:
        return random.choice([True, False, None])
    if kind == 7:
        return msgpack.ExtType(random.randrange(128), random.randbytes(random.choice([0, 1, 2, 3, 4, 8, 16, 17, 256])))
    if kind < 10:
        return [anything(depth - 1) for _ in range(random.randrange(30))]
    return {random.choice([random.randrange(-300, 300), str(random.randrange(3000))]): anything(depth - 1) for _ in range(random.randrange(30))}


with open(sys.argv[1], encoding="utf-8") as file:
    groups = [one for part in json.load(file).values() for one in part]
vectors = [bytes.fromhex(form.replace("-", "")) for one in groups for form in one["msgpack"]]
# The longest forms of each size, which the others seldom reach.
large = [list(range(16)), [0] * 65536, {at: 0 for at in range(16)}, "x" * 32, "x" * 256, "x" * 65536, bytes(65536)]
with open(os.path.join(HERE, "..", "testdata", "values.txt"), "w", encoding="ascii") as out:
    for data in vectors:
        value = msgpack.unpackb(data, strict_map_key=False)
        out.write(f"{data.hex()} {short(value).hex()}\n")
    for value in large + [anything(random.randrange(3)) for _ in range(1500)]:
        written = msgpack.packb(value)
        if len(written) < 1500 or value in large:
            out.write(f"{written.hex()} {short(value).hex()}\n")
print(len(vectors), "vectors")
