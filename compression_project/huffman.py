import heapq
from collections import Counter
import os
import pickle

class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq

def build_tree(text):
    heap = [Node(ch, fr) for ch, fr in Counter(text).items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        node = Node(None, a.freq + b.freq)
        node.left, node.right = a, b
        heapq.heappush(heap, node)

    return heap[0]

def build_codes(node, prefix="", code={}):
    if node.left is None and node.right is None:
        code[node.char] = prefix or "0"
        return code

    if node.left:
        build_codes(node.left, prefix + "0", code)
    if node.right:
        build_codes(node.right, prefix + "1", code)
    return code

def compress_to_file(text, filepath):
    root = build_tree(text)
    codes = build_codes(root, "", {})

    encoded = ''.join(codes[ch] for ch in text)

    # padding
    extra = 8 - len(encoded) % 8
    encoded += "0" * extra
    encoded = f"{extra:08b}" + encoded

    # to bytes
    b = bytearray(int(encoded[i:i+8], 2) for i in range(0, len(encoded), 8))

    temp = filepath + ".tmp"
    with open(temp, "wb") as f:
        pickle.dump(codes, f)
        f.write(b)

    if os.path.getsize(temp) < len(text.encode()):
        os.rename(temp, filepath)
        return True
    else:
        os.remove(temp)
        return False

def huffman_decompress(filepath):
    with open(filepath, "rb") as f:
        codes = pickle.load(f)
        data = f.read()

    bit_str = ''.join(f"{byte:08b}" for byte in data)

    pad = int(bit_str[:8], 2)
    bit_str = bit_str[8:-pad]

    rev = {v: k for k, v in codes.items()}

    cur = ""
    out = ""
    for b in bit_str:
        cur += b
        if cur in rev:
            out += rev[cur]
            cur = ""

    return out