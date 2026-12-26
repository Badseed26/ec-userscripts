# Runs the exact steps the Shortcut uses to put the date and place back on a marked up photo.
# Made up picture and made up places.
import base64, re, struct, sys
base = open(sys.argv[1], "rb").read(); out = sys.argv[2]
CUT = 320
if b"Exif\x00\x00" not in base[:200]:
    # a bare photo info block (orientation only), like a marked up photo comes out with
    ex = b"Exif\x00\x00MM\x00*\x00\x00\x00\x08" + struct.pack(">HHHIHHI", 1, 0x0112, 3, 1, 1, 0, 0)
    base = b"\xff\xd8\xff\xe1" + struct.pack(">H", len(ex) + 2) + ex + base[2:]
OPEN = ('x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description xmlns:exif="http://ns.adobe.com/exif/1.0/" exif:DateTimeOriginal="{d}" '
        'exif:GPSLatitude="{la}" exif:GPSLongitude="{lo}" x:pad="' + "x" * 100)
CLOSE = '"/></rdf:RDF></x:xmpmeta>'
T = CUT + len(CLOSE); assert T % 3 == 0, T
HEAD = b"http://ns.adobe.com/xap/1.0/\x00"
FRONT = base64.b64encode(b"\xe1" + struct.pack(">H", 2 + len(HEAD) + 1 + T + 2) + HEAD + b"<").decode()
TAIL = base64.b64encode(b"  \xff").decode()
assert "=" not in FRONT + TAIL
def run(d, la, lo):
    text = OPEN.format(d=d, la=la, lo=lo)
    pre = text.index('x:pad="') + 7
    assert pre <= CUT <= len(text), (pre, len(text))
    cut = re.match(r"^.{%d}" % CUT, text).group(0) + CLOSE
    enc = base64.b64encode(cut.encode()).decode()
    img = base64.b64encode(base).decode()
    return base64.b64decode(re.sub(r"^/9j/", "/9j/" + FRONT + enc + TAIL, img))
D = "2026-12-21T16:24:00+10:00"
cases = {"0_base": None, "1_short": (D, "-27.47", "153.02"), "2_long": (D, "-27.987654321098765", "152.99876543210987"),
         "3_no_place": (D, "", ""), "4_utc": ("2026-12-21T06:24:00Z", "-27.4698", "153.0251")}
for k, c in cases.items():
    open(f"{out}/{k}.jpg", "wb").write(base if c is None else run(*c))
print("FRONT", FRONT); print("TAIL", TAIL)
i = 2; segs = []
while base[i+1] != 0xDA: segs.append(hex(base[i+1])); i += 2 + int.from_bytes(base[i+2:i+4], "big")
print("base segments", segs)
