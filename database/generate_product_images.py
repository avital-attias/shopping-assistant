"""
Draws one product image (SVG) for every product in 02_seed_data.sql.

Each image is a simple flat illustration: the shape comes from the product's type
(sneaker, sandal, dress, bodysuit...) and is painted in the product's color from the catalog.
The files are written to frontend/public/images/products/<id>.svg; the seed script points
Products.ImageUrl at them ('/images/products/<id>.svg').

Run it again only when products are added or changed in the seed:
    python database/generate_product_images.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_FILE = ROOT / "database" / "02_seed_data.sql"
OUTPUT_DIR = ROOT / "frontend" / "public" / "images" / "products"

# The catalog's Hebrew color names → a soft fill color
COLORS = {
    "לבן": "#f7f7f9", "שחור": "#454a57", "כחול": "#6b9bef", "ורוד": "#f5b3c8", "בז'": "#e8d6ba",
    "צהוב": "#f8d76b", "זית": "#a3ad78", "חום": "#b08466", "אדום": "#ef7d7d", "אפור": "#b5bac6",
    "ירוק": "#8fcfa8", "חאקי": "#cbbf96", "תכלת": "#a9d8f3", "טורקיז": "#6fcfc6", "צבעוני": "#f5b3c8",
}

# A very light background per category (1 = shoes, 2 = kids, 3 = babies)
BACKGROUNDS = {1: "#eef3fb", 2: "#fdf7ea", 3: "#fcf0f4"}


def darker(hex_color: str, factor: float = 0.72) -> str:
    """The outline color: the fill color, a little darker."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(int(r * factor), int(g * factor), int(b * factor))


# ---------- The shapes: each one returns SVG elements, drawn on a 400x300 canvas ----------

def sneaker(c, s):
    return f'''
  <path d="M72 206 C72 170 92 150 122 146 L168 128 C186 121 200 126 210 140 L232 168 C256 176 290 176 314 180 C334 184 340 196 340 210 L340 214 L72 214 Z" fill="{c}" stroke="{s}"/>
  <path d="M168 128 C176 150 190 164 232 168" fill="none" stroke="{s}"/>
  <path d="M180 140 L196 134 M188 152 L206 145 M198 162 L218 156" stroke="{s}"/>
  <rect x="64" y="210" width="284" height="20" rx="10" fill="#ffffff" stroke="{s}"/>'''


def elegant_shoe(c, s):
    return f'''
  <path d="M70 210 C70 186 86 172 112 170 L196 160 C214 158 226 164 238 176 C262 192 304 192 326 196 C342 199 346 208 344 216 L70 216 Z" fill="{c}" stroke="{s}"/>
  <path d="M196 160 C200 176 218 186 238 176" fill="none" stroke="{s}"/>
  <rect x="66" y="212" width="282" height="14" rx="7" fill="{s}"/>
  <rect x="90" y="214" width="34" height="26" rx="5" fill="{s}"/>'''


def flat_shoe(c, s):
    return f'''
  <path d="M74 206 C74 184 92 172 118 172 L292 176 C326 178 342 192 340 214 L74 214 Z" fill="{c}" stroke="{s}"/>
  <path d="M128 182 C170 204 236 204 286 184" fill="#ffffff" stroke="{s}"/>
  <path d="M150 178 L170 160 L190 178" fill="none" stroke="{s}"/>
  <circle cx="170" cy="160" r="7" fill="{s}"/>
  <rect x="68" y="210" width="278" height="14" rx="7" fill="{s}"/>'''


def sandal(c, s):
    return f'''
  <rect x="66" y="204" width="282" height="22" rx="11" fill="#f1e4cf" stroke="{s}"/>
  <path d="M110 204 C120 166 160 154 176 204" fill="none" stroke="{c}" stroke-width="18"/>
  <path d="M206 204 C220 170 262 166 278 204" fill="none" stroke="{c}" stroke-width="18"/>
  <path d="M150 204 C180 186 222 186 246 204" fill="none" stroke="{c}" stroke-width="12"/>
  <circle cx="246" cy="182" r="10" fill="{s}"/>'''


def flip_flop(c, s):
    return f'''
  <ellipse cx="200" cy="190" rx="150" ry="44" fill="{c}" stroke="{s}"/>
  <ellipse cx="200" cy="182" rx="126" ry="30" fill="#ffffff" stroke="{s}"/>
  <path d="M96 178 C130 120 270 120 304 178" fill="none" stroke="{s}" stroke-width="16"/>'''


def boot(c, s):
    return f'''
  <path d="M140 60 L236 60 L236 168 C264 176 306 178 326 190 C342 198 344 212 340 222 L120 222 L120 120 C120 92 128 72 140 60 Z" fill="{c}" stroke="{s}"/>
  <rect x="132" y="52" width="114" height="22" rx="8" fill="{s}"/>
  <path d="M120 150 L236 150" stroke="{s}" stroke-dasharray="10 8"/>
  <rect x="112" y="218" width="236" height="18" rx="8" fill="{s}"/>'''


def first_steps(c, s):
    return f'''
  <path d="M104 210 C100 160 130 120 180 118 C232 116 266 150 290 176 C316 186 320 198 318 214 L104 214 Z" fill="{c}" stroke="{s}"/>
  <rect x="142" y="140" width="96" height="24" rx="12" fill="#ffffff" stroke="{s}"/>
  <circle cx="134" cy="182" r="8" fill="{s}"/>
  <rect x="96" y="208" width="230" height="18" rx="9" fill="#ffffff" stroke="{s}"/>'''


def tshirt(c, s):
    return f'''
  <path d="M146 62 C170 82 230 82 254 62 L320 92 L298 140 L270 130 L270 246 L130 246 L130 130 L102 140 L80 92 Z" fill="{c}" stroke="{s}"/>
  <path d="M168 66 C182 90 218 90 232 66" fill="none" stroke="{s}"/>'''


def stripes_shirt(c, s):
    return tshirt(c, s) + f'''
  <path d="M132 150 L268 150 M132 180 L268 180 M132 210 L268 210" stroke="#ffffff" stroke-width="12"/>'''


def flower_shirt(c, s):
    return tshirt(c, s) + f'''
  <circle cx="200" cy="170" r="14" fill="#ffffff"/><circle cx="200" cy="170" r="6" fill="#f8d76b"/>
  <circle cx="166" cy="206" r="9" fill="#ffffff"/><circle cx="236" cy="210" r="9" fill="#ffffff"/>'''


def print_sweatshirt(c, s):
    return sweatshirt(c, s) + f'''
  <circle cx="200" cy="160" r="22" fill="#ffffff" stroke="{s}"/>'''


def sweatshirt(c, s):
    return f'''
  <path d="M146 62 C170 82 230 82 254 62 L312 86 L334 216 L298 222 L276 132 L272 236 L128 236 L124 132 L102 222 L66 216 L88 86 Z" fill="{c}" stroke="{s}"/>
  <path d="M168 66 C182 90 218 90 232 66" fill="none" stroke="{s}"/>
  <rect x="128" y="224" width="144" height="16" rx="6" fill="{s}" opacity="0.5"/>'''


def hoodie(c, s):
    return sweatshirt(c, s) + f'''
  <path d="M150 64 C150 30 250 30 250 64 C236 92 164 92 150 64 Z" fill="{c}" stroke="{s}"/>
  <path d="M200 80 L200 236" stroke="{s}"/>
  <path d="M186 90 L186 120 M214 90 L214 120" stroke="{s}"/>'''


def coat(c, s):
    return f'''
  <path d="M146 58 C170 76 230 76 254 58 L312 84 L334 226 L298 232 L280 140 L280 252 L120 252 L120 140 L102 232 L66 226 L88 84 Z" fill="{c}" stroke="{s}"/>
  <path d="M200 74 L200 252" stroke="{s}"/>
  <path d="M120 120 L280 120 M120 170 L280 170 M120 216 L280 216" stroke="{s}" opacity="0.55"/>'''


def raincoat(c, s):
    return coat(c, s).replace('<path d="M120 120 L280 120 M120 170 L280 170 M120 216 L280 216" stroke="' + s + '" opacity="0.55"/>', '') + f'''
  <path d="M150 62 C150 28 250 28 250 62 C236 88 164 88 150 62 Z" fill="{c}" stroke="{s}"/>
  <rect x="136" y="186" width="40" height="30" rx="6" fill="none" stroke="{s}"/>
  <rect x="224" y="186" width="40" height="30" rx="6" fill="none" stroke="{s}"/>'''


def pants(c, s):
    return f'''
  <path d="M136 54 L264 54 L284 256 L216 256 L200 120 L184 256 L116 256 Z" fill="{c}" stroke="{s}"/>
  <rect x="136" y="54" width="128" height="20" rx="4" fill="{s}" opacity="0.35"/>'''


def jeans(c, s):
    return pants(c, s) + f'''
  <path d="M148 74 C156 104 176 104 186 92 M252 74 C244 104 224 104 214 92" fill="none" stroke="#ffffff" stroke-width="3"/>'''


def shorts(c, s):
    return f'''
  <path d="M128 80 L272 80 L296 210 L214 216 L200 140 L186 216 L104 210 Z" fill="{c}" stroke="{s}"/>
  <rect x="128" y="80" width="144" height="22" rx="4" fill="{s}" opacity="0.35"/>'''


def dress(c, s):
    return f'''
  <path d="M166 52 L176 52 L182 82 L218 82 L224 52 L234 52 L240 110 C276 160 306 210 316 250 L84 250 C94 210 124 160 160 110 Z" fill="{c}" stroke="{s}"/>
  <path d="M160 116 L240 116" stroke="{s}"/>'''


def party_dress(c, s):
    return dress(c, s) + f'''
  <path d="M108 214 C150 230 250 230 292 214" fill="none" stroke="{s}" stroke-dasharray="4 8"/>
  <circle cx="200" cy="116" r="9" fill="#f5b3c8" stroke="{s}"/>'''


def skirt(c, s):
    return f'''
  <rect x="142" y="78" width="116" height="22" rx="8" fill="{s}" opacity="0.45"/>
  <path d="M142 100 L258 100 C290 150 316 196 324 230 C280 246 120 246 76 230 C84 196 110 150 142 100 Z" fill="{c}" stroke="{s}"/>
  <path d="M170 100 L148 236 M200 100 L200 242 M230 100 L252 236" stroke="#ffffff" stroke-width="3"/>'''


def pajamas(c, s):
    return f'''
  <path d="M110 70 C126 84 162 84 178 70 L220 90 L206 120 L190 114 L190 190 L98 190 L98 114 L82 120 L68 90 Z" fill="{c}" stroke="{s}"/>
  <path d="M224 100 L320 100 L334 248 L290 248 L272 150 L262 248 L218 248 Z" fill="{c}" stroke="{s}"/>
  <circle cx="122" cy="130" r="5" fill="#ffffff"/><circle cx="160" cy="150" r="5" fill="#ffffff"/>
  <circle cx="130" cy="170" r="5" fill="#ffffff"/><circle cx="290" cy="150" r="5" fill="#ffffff"/>
  <circle cx="250" cy="200" r="5" fill="#ffffff"/>'''


def swimsuit(c, s):
    return f'''
  <path d="M158 54 L176 54 L180 98 L220 98 L224 54 L242 54 L246 132 C246 160 266 180 280 210 C250 232 222 238 200 226 C178 238 150 232 120 210 C134 180 154 160 154 132 Z" fill="{c}" stroke="{s}"/>
  <path d="M156 160 C186 172 214 172 244 160" stroke="#ffffff" stroke-width="8" fill="none"/>'''


def swim_boxer(c, s):
    return shorts(c, s) + f'''
  <path d="M188 102 L194 130 M212 102 L206 130" stroke="#ffffff" stroke-width="4"/>
  <path d="M120 170 L160 166 M240 166 L280 170" stroke="#ffffff" stroke-width="6"/>'''


def backpack(c, s):
    return f'''
  <path d="M170 64 C170 36 230 36 230 64" fill="none" stroke="{s}" stroke-width="10"/>
  <rect x="116" y="60" width="168" height="194" rx="44" fill="{c}" stroke="{s}"/>
  <rect x="146" y="164" width="108" height="70" rx="20" fill="#ffffff" stroke="{s}"/>
  <path d="M146 188 L254 188" stroke="{s}"/>'''


def bodysuit(c, s):
    return f'''
  <path d="M164 56 C176 72 224 72 236 56 L292 82 L276 122 L252 114 L252 190 C252 214 236 226 222 236 L178 236 C164 226 148 214 148 190 L148 114 L124 122 L108 82 Z" fill="{c}" stroke="{s}"/>
  <path d="M182 60 C190 76 210 76 218 60" fill="none" stroke="{s}"/>
  <circle cx="186" cy="230" r="4" fill="{s}"/><circle cx="200" cy="232" r="4" fill="{s}"/><circle cx="214" cy="230" r="4" fill="{s}"/>'''


def bodysuit_pack(c, s):
    back = bodysuit("#ffffff", s).replace("<path", '<path transform="translate(-46 -8)"', 1)
    return back + bodysuit(c, s)


def overall(c, s):
    return f'''
  <path d="M166 46 C178 62 222 62 234 46 L288 70 L272 108 L256 102 L262 254 L214 254 L200 186 L186 254 L138 254 L144 102 L128 108 L112 70 Z" fill="{c}" stroke="{s}"/>
  <path d="M200 60 L200 186" stroke="{s}"/>'''


def baby_set(c, s):
    return f'''
  <path d="M96 70 C110 84 146 84 160 70 L198 88 L186 116 L170 110 L170 180 L86 180 L86 110 L70 116 L58 88 Z" fill="#ffffff" stroke="{s}"/>
  <path d="M232 104 L330 104 L340 236 L296 236 L282 160 L268 236 L222 236 Z" fill="{c}" stroke="{s}"/>
  <circle cx="128" cy="128" r="10" fill="{c}"/>'''


def leggings(c, s):
    return f'''
  <path d="M110 60 L190 60 L196 252 L162 252 L150 120 L138 252 L104 252 Z" fill="#ffffff" stroke="{s}"/>
  <path d="M210 60 L290 60 L296 252 L262 252 L250 120 L238 252 L204 252 Z" fill="{c}" stroke="{s}"/>'''


def beanie(c, s):
    return f'''
  <path d="M110 200 C110 120 150 82 200 82 C250 82 290 120 290 200 Z" fill="{c}" stroke="{s}"/>
  <rect x="100" y="192" width="200" height="40" rx="14" fill="{c}" stroke="{s}"/>
  <path d="M130 196 L130 228 M160 196 L160 228 M190 196 L190 228 M220 196 L220 228 M250 196 L250 228 M280 196 L280 228" stroke="{s}" opacity="0.5"/>
  <circle cx="200" cy="74" r="20" fill="{c}" stroke="{s}"/>'''


def sun_hat(c, s):
    return f'''
  <ellipse cx="200" cy="196" rx="158" ry="40" fill="{c}" stroke="{s}"/>
  <path d="M120 196 C120 122 156 96 200 96 C244 96 280 122 280 196 Z" fill="{c}" stroke="{s}"/>
  <path d="M122 174 C170 188 230 188 278 174" fill="none" stroke="#ffffff" stroke-width="12"/>'''


def bib(c, s):
    return f'''
  <path d="M140 60 C140 120 260 120 260 60 L300 60 L300 220 C300 250 270 260 200 260 C130 260 100 250 100 220 L100 60 Z" fill="{c}" stroke="{s}"/>
  <path d="M120 206 C150 236 250 236 280 206 L280 236 L120 236 Z" fill="#ffffff" stroke="{s}"/>
  <circle cx="160" cy="160" r="9" fill="#ffffff"/><circle cx="240" cy="150" r="9" fill="#f8d76b"/><circle cx="200" cy="184" r="9" fill="#a9d8f3"/>'''


def blanket(c, s):
    return f'''
  <rect x="92" y="62" width="216" height="180" rx="24" fill="{c}" stroke="{s}"/>
  <path d="M92 110 L308 110 M92 158 L308 158 M92 206 L308 206 M140 62 L140 242 M200 62 L200 242 M260 62 L260 242" stroke="#ffffff" stroke-width="5" opacity="0.8"/>
  <path d="M244 242 L308 178 L308 242 Z" fill="{s}" opacity="0.25"/>'''


def sleeping_bag(c, s):
    return f'''
  <path d="M166 50 C178 64 222 64 234 50 L270 66 L262 96 L262 228 C262 250 240 262 200 262 C160 262 138 250 138 228 L138 96 L130 66 Z" fill="{c}" stroke="{s}"/>
  <path d="M200 60 L200 230" stroke="{s}" stroke-dasharray="6 6"/>
  <circle cx="200" cy="232" r="6" fill="{s}"/>'''


def socks(c, s):
    return f'''
  <path d="M118 60 L172 60 L172 170 C172 196 196 206 214 214 C234 224 228 254 200 252 L140 250 C120 248 112 232 116 210 Z" fill="{c}" stroke="{s}"/>
  <path d="M218 76 L272 76 L272 182 C272 206 294 214 310 222 C330 232 322 260 296 258 L238 256 C220 254 212 238 216 216 Z" fill="#a9d8f3" stroke="{s}"/>
  <rect x="118" y="60" width="54" height="18" fill="#ffffff" stroke="{s}"/>
  <rect x="218" y="76" width="54" height="18" fill="#ffffff" stroke="{s}"/>
  <circle cx="160" cy="236" r="4" fill="#ffffff"/><circle cx="182" cy="238" r="4" fill="#ffffff"/>'''


def hooded_towel(c, s):
    return f'''
  <path d="M100 100 L300 100 L300 252 L100 252 Z" fill="{c}" stroke="{s}"/>
  <path d="M100 100 L200 40 L300 100 Z" fill="{c}" stroke="{s}"/>
  <circle cx="160" cy="62" r="16" fill="{c}" stroke="{s}"/><circle cx="240" cy="62" r="16" fill="{c}" stroke="{s}"/>
  <path d="M100 222 L300 222" stroke="#a9d8f3" stroke-width="10"/>'''


# Which shape each product gets: first by a word in its name, then by its sub-category
BY_NAME = [
    ("פסים", stripes_shirt), ("פרחים", flower_shirt), ("ג'ינס", jeans), ("ברמודה", shorts),
    ("בוקסר", swim_boxer), ("טול", party_dress), ("קפוצ'ון רוכסן", hoodie), ("הדפס", print_sweatshirt),
    ("מעיל גשם", raincoat), ("מארז 3", bodysuit_pack), ("טייץ", leggings), ("כובע גרב", beanie),
    ("כובע שמש", sun_hat), ("סינר", bib), ("שק שינה", sleeping_bag), ("מגבת", hooded_towel),
]
BY_SUB_CATEGORY = {
    "נעלי ספורט": sneaker, "סניקרס": sneaker, "נעלי טיולים": sneaker, "נעליים אלגנטיות": elegant_shoe,
    "נעליים שטוחות": flat_shoe, "סנדלים": sandal, "כפכפים": flip_flop, "מגפיים": boot,
    "נעלי צעד ראשון": first_steps, "חולצות": tshirt, "מכנסיים": pants, "שמלות": dress,
    "סווטשירטים": sweatshirt, "מעילים": coat, "פיג'מות": pajamas, "בגדי ים": swimsuit,
    "חצאיות": skirt, "אביזרים": backpack, "בגדי גוף": bodysuit, "אוברולים": overall,
    "סטים": baby_set, "שמיכות ועטיפות": blanket, "גרביים": socks, "אמבטיה": hooded_towel,
}

# One product row in the seed, e.g.  ( 1, 1, N'נעלי ספורט', N'נעל ריצה ג''וניור', N'Stride', N'יוניסקס', N'לבן', ...
ROW = re.compile(r"^\(\s*(\d+),\s*(\d+),\s*N'((?:[^']|'')*)',\s*N'((?:[^']|'')*)',\s*N'(?:[^']|'')*',\s*N'(?:[^']|'')*',\s*N'((?:[^']|'')*)'")


def draw(category_id: int, shape, color_name: str) -> str:
    fill = COLORS[color_name]
    outline = darker(fill)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
  <rect width="400" height="300" fill="{BACKGROUNDS[category_id]}"/>
  <ellipse cx="200" cy="262" rx="130" ry="10" fill="#000000" opacity="0.05"/>
  <g stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{shape(fill, outline)}
  </g>
</svg>
'''


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for line in SEED_FILE.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line.strip())
        if not match:
            continue
        product_id, category_id, sub_category, name, color = match.groups()
        sub_category, name, color = (value.replace("''", "'") for value in (sub_category, name, color))
        shape = next((s for word, s in BY_NAME if word in name), BY_SUB_CATEGORY[sub_category])
        (OUTPUT_DIR / f"{product_id}.svg").write_text(draw(int(category_id), shape, color), encoding="utf-8")
        count += 1
    print(f"Wrote {count} images to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
