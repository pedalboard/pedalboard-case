#!/usr/bin/env python3
"""
Generate 1:1 printable SVG template for Hammond 1590DD side panel holes.

Print at 100% scale on A4. Cut out each strip, wrap around the case side,
and use as a drill guide.

Positions extracted from pedalboard-hw KiCad PCB.
"""

# Case dimensions (outer)
case_length = 188.0  # mm (long axis, back/front sides)
case_width = 120.0  # mm (short axis, left/right sides)
case_height = 37.0  # mm

# The main board sits centered below the lid, aligned with the button holes.
# KiCad coordinates of the board point in the middle of the case:
pcb_center_x = 105.0
pcb_center_y = 75.5

# 6.35mm jacks (Neutrik NMJ6HCD2 or REAN NYS215)
jack_hole = 11.4  # mm, leaves room for the insulating stepped washer (10.8mm)
jack_axis_offset = 8.14  # mm from the footprint origin to the jack axis

# Heights from case TOP (template aligns to top edge)
# Using tested values from 3D drill jig, adjusted 0.5mm closer to top
case_height_inner = 37.0  # mm (with bottom plate)
pcb_top_from_bottom = 16.4  # mm (validated with jig)

jack_from_top = case_height_inner - (pcb_top_from_bottom + 8) - 1.0  # 11.6mm
jack_35_from_top = case_height_inner - (pcb_top_from_bottom + 2.5) - 1.0  # 17.1mm
usb_from_top = case_height_inner - (pcb_top_from_bottom + 4) - 1.0  # 15.6mm

jack_height = jack_from_top
jack_35_height = jack_35_from_top
usb_height = usb_from_top
barrel_height = jack_from_top  # same as 6.35mm jacks

# USB-A connector dimensions
usb_width = 14.4  # mm
usb_height_dim = 8.0  # mm (vertical)

# KiCad connector positions
# Left/right sides: KiCad Y maps to position along the SHORT side (120mm)
# Back: KiCad X maps to position along the LONG side (188mm)

# Left side jacks point left, their axis is above the origin (smaller Y)
left_side_kicad_y = [50.0, 91.0, 111.2]  # J8, J20, J19
left_side = [
    case_width / 2.0 + (ky - jack_axis_offset - pcb_center_y)
    for ky in left_side_kicad_y
]

# Right side jacks are rotated by 180 degrees, their axis is below the origin
right_side_kicad_y = [33.8, 74.8, 95.0]  # J5, J18, J22
right_side = [
    case_width / 2.0 + (ky + jack_axis_offset - pcb_center_y)
    for ky in right_side_kicad_y
]

# Back connectors: KiCad X of the connector center
back_connectors_kicad_x = {
    "J10 USB": 49.58,
}

# MIDI 3.5mm jacks: symmetric ±15mm from case center (validated with jig)
MIDI_OFFSET_FROM_CENTER = 15.0
MIDI_1_POS_OUTSIDE = (
    case_length / 2.0 - MIDI_OFFSET_FROM_CENTER
)  # 79mm from left outside
MIDI_2_POS_OUTSIDE = (
    case_length / 2.0 + MIDI_OFFSET_FROM_CENTER
)  # 109mm from left outside

# Barrel jack is independent of PCB, fixed position from jig
BARREL_POS_OUTSIDE = 39.0  # mm from left, looking from outside back

# Hole data: (distance_from_left_edge, height, diameter, label)
# Left side (strip = 120mm wide, looking from outside)
# Distances are from the back edge of the case
left_holes = [
    (left_side[0], jack_height, jack_hole, "J8"),
    (left_side[1], jack_height, jack_hole, "J20"),
    (left_side[2], jack_height, jack_hole, "J19"),
]

# Right side (mirror of left — looking from outside, back is on opposite end)
right_holes = [
    (case_width - right_side[0], jack_height, jack_hole, "J5"),
    (case_width - right_side[1], jack_height, jack_hole, "J18"),
    (case_width - right_side[2], jack_height, jack_hole, "J22"),
]

# Back (looking from outside the back, left/right is mirrored from PCB)
back_holes = []
for label, kx in back_connectors_kicad_x.items():
    # Mirror: looking from outside back, left and right are swapped
    pos_from_left_outside = case_length / 2.0 - (kx - pcb_center_x)
    if "USB" in label:
        back_holes.append((pos_from_left_outside, usb_height, 0, label))

# MIDI jacks: symmetric from case center (validated with jig)
back_holes.append((MIDI_1_POS_OUTSIDE, jack_35_height, 6, "J1 MIDI"))
back_holes.append((MIDI_2_POS_OUTSIDE, jack_35_height, 6, "J3 MIDI"))

# Barrel jack at fixed position (independent of PCB, same height as 6.35mm jacks)
back_holes.append((BARREL_POS_OUTSIDE, jack_height, 8, "J7 PWR"))


def svg_strip(holes, strip_length, strip_height, title, left_end, usb_slot=None):
    """Generate SVG for one side strip."""
    margin = 10
    w = strip_length + 2 * margin
    h = strip_height + margin + 17  # title above, notes below

    lines = []
    lines.append(f"<g>")
    lines.append(
        f'  <text x="{margin}" y="12" font-size="4" font-family="sans-serif">'
        f"{title} ({strip_length:.0f}mm x {strip_height:.0f}mm)</text>"
    )

    # Outline
    lines.append(
        f'  <rect x="{margin}" y="{margin + 8}" width="{strip_length}" height="{strip_height}" '
        f'fill="none" stroke="black" stroke-width="0.3"/>'
    )

    # Center line (horizontal, at middle height)
    center_y = margin + 8 + strip_height / 2.0
    lines.append(
        f'  <line x1="{margin}" y1="{center_y}" x2="{margin + strip_length}" y2="{center_y}" '
        f'stroke="gray" stroke-width="0.15" stroke-dasharray="2,2"/>'
    )
    lines.append(
        f'  <text x="{margin + strip_length + 1}" y="{center_y + 1}" '
        f'font-size="2" font-family="sans-serif" fill="gray">{strip_height / 2:.1f}mm</text>'
    )

    # Center line (vertical, at middle of strip length)
    center_x = margin + strip_length / 2.0
    lines.append(
        f'  <line x1="{center_x}" y1="{margin + 8}" x2="{center_x}" y2="{margin + 8 + strip_height}" '
        f'stroke="gray" stroke-width="0.15" stroke-dasharray="2,2"/>'
    )
    lines.append(
        f'  <text x="{center_x + 1}" y="{margin + 8 - 2}" '
        f'font-size="2" font-family="sans-serif" fill="gray">{strip_length / 2:.0f}mm</text>'
    )

    # Holes
    for dist, height, dia, label in holes:
        cx = margin + dist
        cy = margin + 8 + height  # height measured from top

        if dia == 0 and usb_slot:
            # USB-A rectangular slot — draw rectangle + two 8mm drill holes
            sw, sh = usb_slot
            lines.append(
                f'  <rect x="{cx - sw / 2}" y="{cy - sh / 2}" width="{sw}" height="{sh}" '
                f'fill="none" stroke="red" stroke-width="0.3" stroke-dasharray="1,1"/>'
            )
            # Center mark
            lines.append(
                f'  <line x1="{cx - 2}" y1="{cy}" x2="{cx + 2}" y2="{cy}" stroke="red" stroke-width="0.15"/>'
            )
            lines.append(
                f'  <line x1="{cx}" y1="{cy - 2}" x2="{cx}" y2="{cy + 2}" stroke="red" stroke-width="0.15"/>'
            )
            # Two 8mm holes at ends of slot (centers 6.4mm apart)
            drill_r = 4.0
            pilot_offset = sw / 2 - drill_r
            lines.append(
                f'  <circle cx="{cx - pilot_offset}" cy="{cy}" r="{drill_r}" '
                f'fill="none" stroke="blue" stroke-width="0.3"/>'
            )
            lines.append(
                f'  <circle cx="{cx + pilot_offset}" cy="{cy}" r="{drill_r}" '
                f'fill="none" stroke="blue" stroke-width="0.3"/>'
            )
            # Crosshairs on drill centers
            lines.append(
                f'  <line x1="{cx - pilot_offset - 2}" y1="{cy}" x2="{cx - pilot_offset + 2}" y2="{cy}" stroke="blue" stroke-width="0.15"/>'
            )
            lines.append(
                f'  <line x1="{cx - pilot_offset}" y1="{cy - 2}" x2="{cx - pilot_offset}" y2="{cy + 2}" stroke="blue" stroke-width="0.15"/>'
            )
            lines.append(
                f'  <line x1="{cx + pilot_offset - 2}" y1="{cy}" x2="{cx + pilot_offset + 2}" y2="{cy}" stroke="blue" stroke-width="0.15"/>'
            )
            lines.append(
                f'  <line x1="{cx + pilot_offset}" y1="{cy - 2}" x2="{cx + pilot_offset}" y2="{cy + 2}" stroke="blue" stroke-width="0.15"/>'
            )
            # Label
            lines.append(
                f'  <text x="{cx}" y="{cy - sh / 2 - 2}" font-size="3" font-family="sans-serif" '
                f'text-anchor="middle" fill="red">{label} (2x 8mm drill, file to {sw}x{sh}mm)</text>'
            )
        else:
            r = dia / 2.0
            lines.append(
                f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="red" stroke-width="0.3"/>'
            )
            # Crosshair
            lines.append(
                f'  <line x1="{cx - r - 1}" y1="{cy}" x2="{cx + r + 1}" y2="{cy}" stroke="red" stroke-width="0.15"/>'
            )
            lines.append(
                f'  <line x1="{cx}" y1="{cy - r - 1}" x2="{cx}" y2="{cy + r + 1}" stroke="red" stroke-width="0.15"/>'
            )
            # Label
            lines.append(
                f'  <text x="{cx}" y="{cy - r - 2}" font-size="3" font-family="sans-serif" '
                f'text-anchor="middle" fill="red">{label} dia {dia}</text>'
            )

    # Edge labels
    lines.append(
        f'  <text x="{margin - 1}" y="{margin + 8 + strip_height + 4}" '
        f'font-size="2.5" font-family="sans-serif">bottom edge</text>'
    )
    lines.append(
        f'  <text x="{margin - 1}" y="{margin + 8 - 2}" '
        f'font-size="2.5" font-family="sans-serif">top edge (align here)</text>'
    )
    lines.append(
        f'  <text x="{margin}" y="{margin + 8 + strip_height + 8}" '
        f'font-size="2" font-family="sans-serif" fill="gray">left = {left_end} of case</text>'
    )

    lines.append(f"</g>")
    return lines, w, h


# Generate full SVG with all three strips
svg_parts = []
total_height = 0
max_width = 0

strips = [
    (
        "Left side (looking from outside)",
        left_holes,
        case_width,
        case_height,
        "back",
        None,
    ),
    (
        "Right side (looking from outside)",
        right_holes,
        case_width,
        case_height,
        "front",
        None,
    ),
    (
        "Back (looking from outside)",
        back_holes,
        case_length,
        case_height,
        "right side",
        (usb_width, usb_height_dim),
    ),
]

y_offset = 0
for title, holes, length, height, left_end, usb in strips:
    part_lines, w, h = svg_strip(holes, length, height, title, left_end, usb_slot=usb)
    svg_parts.append((y_offset, part_lines))
    y_offset += h + 2
    max_width = max(max_width, w)

total_height = y_offset

# A4 landscape: 297x210mm
page_w = 297
page_h = 210

svg = []
svg.append(f'<?xml version="1.0" encoding="UTF-8"?>')
svg.append(
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{page_w}mm" height="{page_h}mm" '
    f'viewBox="0 0 {page_w} {page_h}">'
)

# Center on page
x_off = (page_w - max_width) / 2
y_off = (page_h - total_height) / 2

for y, lines in svg_parts:
    svg.append(f'<g transform="translate({x_off},{y_off + y})">')
    svg.extend(lines)
    svg.append("</g>")

svg.append("</svg>")

print("\n".join(svg))
