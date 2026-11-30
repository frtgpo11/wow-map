"""Minimaler Leser für die lokale CASC-Ablage des WoW-Clients (nur lesen).

Liest Dateien per FileDataID aus D:\\Spiele\\World of Warcraft\\Data für den
WoW-Forever-Build (Produkt wowf) und bevorzugt die deutsche Sprachvariante (deDE).

    from casc_lokal import Casc
    c = Casc()                     # Standardpfade/Build aus .build.info (Produkt wowf)
    daten = c.lese(8025526)        # bytes oder None
"""
import os, struct, zlib, glob

WOW = r'D:\Spiele\World of Warcraft'
LOC_DEDE = 0x20
LOC_ENUS = 0x2


def _blte(buf):
    if buf[:4] != b'BLTE':
        raise ValueError('kein BLTE')
    hsize = struct.unpack('>I', buf[4:8])[0]
    if hsize == 0:
        chunks = [(len(buf) - 8, None)]
        pos = 8
    else:
        count = struct.unpack('>I', b'\0' + buf[9:12])[0]
        chunks = []
        p = 12
        for _ in range(count):
            csize, dsize = struct.unpack('>II', buf[p:p + 8])
            chunks.append((csize, dsize))
            p += 24
        pos = hsize
    out = []
    for csize, _ in chunks:
        c = buf[pos:pos + csize]
        pos += csize
        mode = c[:1]
        if mode == b'N':
            out.append(c[1:])
        elif mode == b'Z':
            out.append(zlib.decompress(c[1:]))
        elif mode == b'F':
            out.append(_blte(c[1:]))
        elif mode == b'E':
            raise ValueError('verschlüsselt')
        else:
            raise ValueError('unbekannter BLTE-Modus %r' % mode)
    return b''.join(out)


def _rot(x, k):
    return ((x << k) | (x >> (32 - k))) & 0xFFFFFFFF


def namens_hash(pfad):
    """Blizzards Namens-Hash: Jenkins hashlittle2 über den Pfad in Großbuchstaben mit Backslashes, (c << 32) | b."""
    data = pfad.upper().replace('/', '\\').encode('ascii')
    n = len(data)
    a = b = c = (0xDEADBEEF + n) & 0xFFFFFFFF
    M = 0xFFFFFFFF
    i = 0
    while n > 12:
        a = (a + struct.unpack_from('<I', data, i)[0]) & M
        b = (b + struct.unpack_from('<I', data, i + 4)[0]) & M
        c = (c + struct.unpack_from('<I', data, i + 8)[0]) & M
        a = (a - c) & M; a ^= _rot(c, 4); c = (c + b) & M
        b = (b - a) & M; b ^= _rot(a, 6); a = (a + c) & M
        c = (c - b) & M; c ^= _rot(b, 8); b = (b + a) & M
        a = (a - c) & M; a ^= _rot(c, 16); c = (c + b) & M
        b = (b - a) & M; b ^= _rot(a, 19); a = (a + c) & M
        c = (c - b) & M; c ^= _rot(b, 4); b = (b + a) & M
        i += 12; n -= 12
    if n == 0:
        return (c << 32) | b
    rest = data[i:] + b'\0' * (12 - n)
    a = (a + struct.unpack_from('<I', rest, 0)[0]) & M
    b = (b + struct.unpack_from('<I', rest, 4)[0]) & M
    c = (c + struct.unpack_from('<I', rest, 8)[0]) & M
    c ^= b; c = (c - _rot(b, 14)) & M
    a ^= c; a = (a - _rot(c, 11)) & M
    b ^= a; b = (b - _rot(a, 25)) & M
    c ^= b; c = (c - _rot(b, 16)) & M
    a ^= c; a = (a - _rot(c, 4)) & M
    b ^= a; b = (b - _rot(a, 14)) & M
    c ^= b; c = (c - _rot(b, 24)) & M
    return (c << 32) | b


class Casc:
    def __init__(self, wow=WOW, produkt='wowf'):
        self.data = os.path.join(wow, 'Data')
        bc = self._build_config(wow, produkt)
        cfg = {}
        for line in open(self._cfgpath(bc), encoding='utf-8'):
            if ' = ' in line:
                k, v = line.strip().split(' = ', 1)
                cfg[k] = v.split()
        self.build_name = cfg.get('build-name', ['?'])[0]
        self._lade_index()
        enc_ekey = bytes.fromhex(cfg['encoding'][1])
        self._lade_encoding(self._lese_ekey(enc_ekey))
        root_ckey = bytes.fromhex(cfg['root'][0])
        self._lade_root(self._lese_ckey(root_ckey))

    # --- Konfiguration -------------------------------------------------
    def _build_config(self, wow, produkt):
        lines = open(os.path.join(wow, '.build.info'), encoding='utf-8').read().splitlines()
        head = [h.split('!')[0] for h in lines[0].split('|')]
        for l in lines[1:]:
            row = dict(zip(head, l.split('|')))
            if row.get('Product') == produkt:
                return row['Build Key']
        raise ValueError('Produkt nicht gefunden: ' + produkt)

    def _cfgpath(self, h):
        return os.path.join(self.data, 'config', h[:2], h[2:4], h)

    # --- Lokaler Index (EKey -> Archiv, Offset, Größe) ------------------
    def _lade_index(self):
        neueste = {}
        for f in glob.glob(os.path.join(self.data, 'data', '*.idx')):
            n = os.path.basename(f)
            b, v = int(n[:2], 16), int(n[2:10], 16)
            if b not in neueste or v > neueste[b][0]:
                neueste[b] = (v, f)
        self.index = {}
        for _, f in neueste.values():
            buf = open(f, 'rb').read()
            hlen = struct.unpack('<I', buf[:4])[0]
            p = (8 + hlen + 0x0F) & ~0x0F
            blen = struct.unpack('<I', buf[p:p + 4])[0]
            p += 8
            end = p + blen
            while p + 18 <= end:
                key = buf[p:p + 9]
                hi = buf[p + 9]
                lo = struct.unpack('>I', buf[p + 10:p + 14])[0]
                size = struct.unpack('<I', buf[p + 14:p + 18])[0]
                archiv = (hi << 2) | (lo >> 30)
                off = lo & 0x3FFFFFFF
                if key not in self.index:
                    self.index[key] = (archiv, off, size)
                p += 18

    def _lese_ekey(self, ekey):
        e = self.index.get(ekey[:9])
        if not e:
            return None
        archiv, off, size = e
        with open(os.path.join(self.data, 'data', 'data.%03d' % archiv), 'rb') as fh:
            fh.seek(off)
            raw = fh.read(size)
        return _blte(raw[30:])

    # --- Encoding (CKey -> EKey) --------------------------------------
    def _lade_encoding(self, buf):
        if buf[:2] != b'EN':
            raise ValueError('Encoding-Datei ungültig')
        ck, ek = buf[3], buf[4]
        cpkb = struct.unpack('>H', buf[5:7])[0]
        cpages = struct.unpack('>I', buf[9:13])[0]
        espec = struct.unpack('>I', buf[18:22])[0]
        p = 22 + espec + cpages * (ck + 16)
        psize = cpkb * 1024
        self.enc = {}
        for i in range(cpages):
            q, end = p + i * psize, p + (i + 1) * psize
            while q < end:
                n = buf[q]
                if n == 0:
                    break
                ckey = buf[q + 6:q + 6 + ck]
                ekey = buf[q + 6 + ck:q + 6 + ck + ek]
                self.enc[ckey] = ekey
                q += 6 + ck + ek * n

    def _lese_ckey(self, ckey):
        ekey = self.enc.get(ckey)
        return self._lese_ekey(ekey) if ekey else None

    # --- Root (FileDataID -> CKey, nach Sprache) -----------------------
    def _lade_root(self, buf):
        self.root = {}
        self.namen = {}   # Namens-Hash (Jenkins hashlittle2 des Pfads) -> FileDataID
        if buf[:4] == b'TSFM':
            hsize, version = struct.unpack('<II', buf[4:12])
            p = hsize if version >= 1 and hsize < 100 else 12
            if hsize >= 100:  # altes Format ohne Version
                p, version = 12, 0
        else:
            p, version = 0, 0
        while p < len(buf):
            if version >= 2:
                n, loc, f1, f2 = struct.unpack('<IIII', buf[p:p + 16])
                f3 = buf[p + 16]
                content = f1 | f2 | (f3 << 17)
                p += 17
            else:
                n, content, loc = struct.unpack('<III', buf[p:p + 12])
                p += 12
            deltas = struct.unpack('<%di' % n, buf[p:p + 4 * n])
            p += 4 * n
            ckeys = [buf[p + 16 * i:p + 16 * i + 16] for i in range(n)]
            p += 16 * n
            hashes = None
            if not (content & 0x10000000):
                hashes = struct.unpack('<%dQ' % n, buf[p:p + 8 * n])
                p += 8 * n
            fid = -1
            for i, (d, ckey) in enumerate(zip(deltas, ckeys)):
                fid += d + 1
                self.root.setdefault(fid, []).append((loc, ckey))
                if hashes:
                    self.namen[hashes[i]] = fid

    def fid(self, pfad):
        """FileDataID zu einem Dateipfad (z. B. 'Fonts\\FRIZQT__.TTF') über den Namens-Hash im Root, sonst None."""
        return self.namen.get(namens_hash(pfad))

    def lese_pfad(self, pfad, sprache=LOC_DEDE):
        f = self.fid(pfad)
        return self.lese(f, sprache) if f is not None else None

    def varianten(self, fid):
        return self.root.get(int(fid), [])

    def lese(self, fid, sprache=LOC_DEDE):
        v = self.varianten(fid)
        if not v:
            return None
        for wunsch in (sprache, LOC_ENUS):
            for loc, ckey in v:
                if loc & wunsch:
                    d = self._lese_ckey(ckey)
                    if d is not None:
                        return d
        for loc, ckey in v:
            d = self._lese_ckey(ckey)
            if d is not None:
                return d
        return None


if __name__ == '__main__':
    import sys, time
    t = time.time()
    c = Casc()
    print(c.build_name, len(c.index), 'Indexeinträge', len(c.enc), 'Encoding', len(c.root), 'Root', round(time.time() - t, 1), 's')
    for fid in sys.argv[1:]:
        print(fid, [hex(l) for l, _ in c.varianten(fid)], len(c.lese(fid) or b''))
