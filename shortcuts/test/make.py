# Test images for putting the date and place back on a JPEG with base64 text only,
# the same way a Shortcut would do it. Made up picture and made up place.
import base64, re, struct, sys, os
base = open(sys.argv[1], "rb").read(); out = sys.argv[2]
N = 600
HEAD = b"http://ns.adobe.com/xap/1.0/\x00"
def inject(jpg, text):
    # text starts after the first "<", which sits in the fixed front part so everything lines up in 3s
    t = (text + " " * N)[:N]; assert t.isascii()
    seglen = 2 + len(HEAD) + 1 + N + 2
    front = base64.b64encode(b"\xe1" + struct.pack(">H", seglen) + HEAD + b"<").decode()
    tail = base64.b64encode(b"  \xff").decode()
    assert "=" not in front + tail
    b = base64.b64encode(jpg).decode()
    new = re.sub(r"^/9j/", "/9j/" + front + base64.b64encode(t.encode()).decode() + tail, b)
    return base64.b64decode(new), front, tail
def xmp(date, lat, lon):
    return ('x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description xmlns:exif="http://ns.adobe.com/exif/1.0/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/" '
            f'photoshop:DateCreated="{date}" exif:DateTimeOriginal="{date}" exif:GPSLatitude="{lat}" exif:GPSLongitude="{lon}"/>'
            '</rdf:RDF></x:xmpmeta>')
D = "2026-12-21T16:24:00+10:00"
cases = {
 "a_none": None,
 "b_degmin": (D, "27,28.2000S", "153,1.2000E"),
 "c_zerodeg_min": (D, "0,1648.2S", "0,9181.2E"),
 "d_decimal_comma0": (D, "27.47,0S", "153.02,0E"),
 "e_negative_N": (D, "-27.47,0N", "153.02,0E"),
 "f_plain_decimal": (D, "-27.4700", "153.0200"),
 "g_no_place": (D, "", ""),
 "h_no_offset": ("2026-12-21T16:24:00", "27,28.2000S", "153,1.2000E"),
}
for k, c in cases.items():
    if c is None: open(f"{out}/{k}.jpg", "wb").write(base); continue
    x = xmp(*c); assert len(x) <= N, len(x)
    d, f, t = inject(base, x); open(f"{out}/{k}.jpg", "wb").write(d)
print("text length", len(xmp(*cases["b_degmin"])), "front", f, "tail", t)
