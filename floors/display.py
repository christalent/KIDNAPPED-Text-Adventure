"""SoftSide lines 300-373. Floor engines supply object and exit visibility."""

_DIRECTIONS = (("W", "WEST"), ("N", "NORTH"), ("E", "EAST"),
               ("S", "SOUTH"), ("U", "UP"), ("D", "DOWN"))


def source_display(floor, room, items, notice="", blocked=()):
    """Build a screen without modifying the room table or advancing time."""
    heading = "YOU'RE " + room["name"]
    lines = [heading.ljust(50) + f"FLOOR {floor}"]  # PRINT@50
    exits = [word for d, word in _DIRECTIONS if d in room["exits"] and d not in blocked]
    if exits:
        lines.append("SOME EXITS ARE:  " + " ".join(exits))
    if items:
        lines.extend(("", "THINGS YOU SEE HERE:"))
        lines.extend("  " + item for item in items)
    if notice:
        lines.extend(("", notice))
    return "\n".join(lines)
