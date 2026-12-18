"""Pure-Python QR code generator (byte mode, versions 1-10, EC level L/M). No dependencies.

Used for the daily queue QR code. Verified in tests by decoding the rendered image with OpenCV.
"""
# RS block table for EC level L: (version, total_codewords, [(blocks, data_codewords, ec_codewords), ...])
RS_L = {
    1: (26, [(1, 19, 7)]), 2: (44, [(1, 34, 10)]), 3: (70, [(1, 55, 15)]), 4: (100, [(1, 80, 20)]), 5: (134, [(1, 108, 26)]),
    6: (172, [(2, 68, 18)]), 7: (196, [(2, 78, 20)]), 8: (242, [(2, 97, 24)]), 9: (272, [(2, 116, 30)]),
    10: (346, [(2, 68, 18), (2, 69, 18)]),
}
RS_M = {
    1: (26, [(1, 16, 10)]), 2: (44, [(1, 28, 16)]), 3: (70, [(1, 44, 26)]), 4: (100, [(2, 32, 18)]), 5: (134, [(2, 43, 24)]),
    6: (172, [(4, 27, 16)]), 7: (196, [(4, 31, 18)]), 8: (242, [(2, 38, 22), (2, 39, 22)]), 9: (272, [(3, 36, 22), (2, 37, 22)]),
    10: (346, [(4, 43, 26), (1, 44, 26)]),
}
ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50]}

# ------------------------------------------------------------------ GF(256)
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x; LOG[_x] = _i
    _x <<= 1
    if _x & 0x100: _x ^= 0x11d
for _i in range(255, 512): EXP[_i] = EXP[_i - 255]


def _mul(a, b):
    if a == 0 or b == 0: return 0
    return EXP[LOG[a] + LOG[b]]


def _rs_gen(n):
    g = [1]
    for i in range(n):
        ng = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            ng[j] ^= c
            ng[j + 1] ^= _mul(c, EXP[i])
        g = ng
    return g


def _rs_encode(data, n):
    g = _rs_gen(n)
    res = [0] * n
    for b in data:
        f = b ^ res[0]
        res = res[1:] + [0]
        if f:
            for j, gc in enumerate(g[1:]):
                res[j] ^= _mul(gc, f)
    return res


def _bch(data, bits, gen):
    v = data << bits
    gl = gen.bit_length()
    while v.bit_length() >= gl: v ^= gen << (v.bit_length() - gl)
    return (data << bits) | v


FORMAT_L = 1
FORMAT_BITS = {1: 0b01}  # EC level indicator for L = 01


class QR:
    def __init__(self, text, ec="L", version=None, mask=None):
        data = text.encode("utf8")
        self.table = RS_L if ec == "L" else RS_M
        self.ecbits = 0b01 if ec == "L" else 0b00
        self.version = version or self._choose_version(len(data))
        total, blocks = self.table[self.version]
        cap = sum(b[0] * b[1] for b in blocks)
        cbits = 8 if self.version < 10 else 16
        self.data_codewords = self._encode(data, cap, cbits)
        self.blocks = blocks
        self.matrix = [[0] * (17 + 4 * self.version) for _ in range(17 + 4 * self.version)]
        self.func = [[False] * (17 + 4 * self.version) for _ in range(17 + 4 * self.version)]
        self.n = 17 + 4 * self.version
        self._patterns()
        self._place_data()
        best = None
        for m in range(8) if mask is None else [mask]:
            self._apply_mask(m)
            self._format(m)
            p = self._penalty()
            if best is None or p < best[0]: best = (p, m)
            self._apply_mask(m)  # undo
        self._apply_mask(best[1]); self._format(best[1]); self.mask = best[1]

    # ------------------------------------------------------------ encoding
    def _choose_version(self, n):
        for v in range(1, 11):
            total, blocks = self.table[v]
            cap = sum(b[0] * b[1] for b in blocks) * 8
            cbits = 8 if v < 10 else 16
            if 4 + cbits + n * 8 <= cap: return v
        raise ValueError("text too long for QR (max ~230 bytes)")

    def _encode(self, data, cap, cbits):
        bits = []

        def put(val, n):
            for i in range(n - 1, -1, -1): bits.append((val >> i) & 1)
        put(0b0100, 4); put(len(data), cbits)
        for b in data: put(b, 8)
        for _ in range(min(4, cap * 8 - len(bits))): bits.append(0)
        while len(bits) % 8: bits.append(0)
        out = [sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, len(bits), 8)]
        pad = [0xEC, 0x11]; k = 0
        while len(out) < cap:
            out.append(pad[k % 2]); k += 1
        return out

    def _interleave(self):
        blocks, pos, db, eb = [], 0, [], []
        for nb, dc, ec in self.blocks:
            for _ in range(nb):
                d = self.data_codewords[pos:pos + dc]; pos += dc
                blocks.append((d, _rs_encode(d, ec)))
        for i in range(max(len(b[0]) for b in blocks)):
            for d, e in blocks:
                if i < len(d): db.append(d[i])
        for i in range(max(len(b[1]) for b in blocks)):
            for d, e in blocks:
                eb.append(e[i])
        return db + eb

    # ------------------------------------------------------------ drawing
    def _set(self, r, c, v, fn=True):
        self.matrix[r][c] = v
        if fn: self.func[r][c] = True

    def _finder(self, r, c):
        for i in range(-1, 8):
            for j in range(-1, 8):
                rr, cc = r + i, c + j
                if 0 <= rr < self.n and 0 <= cc < self.n:
                    v = 0 if (i in (-1, 7) or j in (-1, 7)) else (1 if (i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4)) else 0)
                    self._set(rr, cc, v)

    def _patterns(self):
        n = self.n
        self._finder(0, 0); self._finder(0, n - 7); self._finder(n - 7, 0)
        for i in range(n):
            if not self.func[6][i]: self._set(6, i, 1 if i % 2 == 0 else 0)
            if not self.func[i][6]: self._set(i, 6, 1 if i % 2 == 0 else 0)
        for r in ALIGN[self.version]:
            for c in ALIGN[self.version]:
                if (r == 6 and c == 6) or (r == 6 and c == n - 7) or (r == n - 7 and c == 6): continue
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        self._set(r + i, c + j, 1 if (max(abs(i), abs(j)) in (0, 2)) else 0)
        # reserve format areas (value filled later)
        for i in range(9):
            if not self.func[8][i]: self._set(8, i, 0)
            if not self.func[i][8]: self._set(i, 8, 0)
        for i in range(8):
            if not self.func[8][n - 1 - i]: self._set(8, n - 1 - i, 0)
            if not self.func[n - 1 - i][8]: self._set(n - 1 - i, 8, 0)
        self._set(n - 8, 8, 1)
        if self.version >= 7:
            for i in range(6):
                for j in range(3):
                    self._set(n - 11 + j, i, 0)
                    self._set(i, n - 11 + j, 0)

    def _place_data(self):
        bits = []
        for b in self._interleave():
            for i in range(7, -1, -1): bits.append((b >> i) & 1)
        n = self.n
        idx = 0; up = True
        for col in range(n - 1, 0, -2):
            if col <= 6: col -= 1
            rng = range(n - 1, -1, -1) if up else range(n)
            for row in rng:
                for c in (col, col - 1):
                    if c < 0 or c >= n: continue
                    if not self.func[row][c]:
                        self.matrix[row][c] = bits[idx] if idx < len(bits) else 0
                        idx += 1
            up = not up

    def _apply_mask(self, m):
        n = self.n
        for i in range(n):
            for j in range(n):
                if self.func[i][j]: continue
                v = ((i + j) % 2 == 0) if m == 0 else ((i % 2 == 0) if m == 1 else ((j % 3 == 0) if m == 2 else ((i + j) % 3 == 0) if m == 3 else
                    ((i // 2 + j // 3) % 2 == 0) if m == 4 else ((i * j) % 2 + (i * j) % 3 == 0) if m == 5 else (((i * j) % 2 + (i * j) % 3) % 2 == 0) if m == 6 else (((i + j) % 2 + (i * j) % 3) % 2 == 0)))
                self.matrix[i][j] ^= 1 if v else 0

    def _format(self, m):
        n = self.n
        bits = _bch((self.ecbits << 3) | m, 10, 0x537) ^ 0x5412
        def b(i): return (bits >> i) & 1
        for i in range(15):
            bit = (bits >> i) & 1
            # vertical copy (left of the top-left finder / above the bottom-left finder)
            if i < 6: self.matrix[i][8] = bit
            elif i < 8: self.matrix[i + 1][8] = bit
            else: self.matrix[n - 15 + i][8] = bit
            # horizontal copy (top-right finder / right of the top-left finder)
            if i < 8: self.matrix[8][n - 1 - i] = bit
            elif i == 8: self.matrix[8][7] = bit
            else: self.matrix[8][14 - i] = bit
        self.matrix[n - 8][8] = 1
        if self.version >= 7:
            vbits = _bch(self.version, 12, 0x1F25)
            for i in range(18):
                r, c = i // 3, i % 3
                self.matrix[n - 11 + c][r] = (vbits >> i) & 1
                self.matrix[r][n - 11 + c] = (vbits >> i) & 1

    def _penalty(self):
        n = self.n; m = self.matrix; p = 0
        # N1 runs
        for line in (m, [list(x) for x in zip(*m)]):
            for row in line:
                run = 1
                for i in range(1, n):
                    if row[i] == row[i - 1]: run += 1
                    else:
                        if run >= 5: p += 3 + run - 5
                        run = 1
                if run >= 5: p += 3 + run - 5
        # N2 2x2
        for i in range(n - 1):
            for j in range(n - 1):
                if m[i][j] == m[i][j + 1] == m[i + 1][j] == m[i + 1][j + 1]: p += 3
        # N3 finder-like patterns
        pats = ([1, 0, 1, 1, 1, 0, 1], [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1], [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0])
        for line in (m, [list(x) for x in zip(*m)]):
            for row in line:
                for k in range(n - 10):
                    seg = row[k:k + 11]
                    if seg == pats[1] or seg == pats[2]: p += 40
        dark = sum(map(sum, m)); total = n * n
        p += 10 * (abs(100 * dark // total - 50) // 5)
        return p

    def svg(self, scale=8, border=4, dark="#000", light="#fff"):
        n = self.n; s = scale; size = (n + 2 * border) * s
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" shape-rendering="crispEdges">',
               f'<rect width="100%" height="100%" fill="{light}"/>']
        for i in range(n):
            for j in range(n):
                if self.matrix[i][j]:
                    out.append(f'<rect x="{(j + border) * s}" y="{(i + border) * s}" width="{s}" height="{s}" fill="{dark}"/>')
        out.append("</svg>")
        return "".join(out)

    def rows(self):
        return self.matrix


def qr_svg(text, scale=8, border=4):
    return QR(text).svg(scale, border)
