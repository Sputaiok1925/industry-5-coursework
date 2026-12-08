"""Generate the conveyor cell's ArchiMate Model Exchange XML."""

import argparse
from pathlib import Path
from xml.etree import ElementTree as ET


AM = "http://www.opengroup.org/xsd/archimate/3.0/"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
ET.register_namespace("", AM)
ET.register_namespace("xsi", XSI)

# The layer is the RAMI 4.0 mapping. The type is the ArchiMate concept type.
ELEMENTS = {
    "drive": ("Equipment", "Asset", "Conveyor drives", "CV-01 and CV-02, including the motor, encoder and bearing sensors."),
    "plc": ("Device", "Integration", "Cell PLC", "Controls the cell locally and exposes drive state for read-only collection."),
    "gateway": ("ApplicationComponent", "Integration", "Cell gateway", "Reads PLC telemetry, publishes 1 Hz features and buffers records across uplink outages."),
    "broker": ("ApplicationComponent", "Communication", "Plant MQTT broker", "Transfers feature packets from the cell to the plant ingestion service."),
    "ingest": ("ApplicationComponent", "Information", "Telemetry ingestion", "Validates feature packets and stores them by site, stream and sequence."),
    "history": ("DataObject", "Information", "Drive telemetry history", "Stores timestamped per-drive observations, quality flags and operating state."),
    "condition": ("DataObject", "Information", "Condition status", "Contains the per-drive condition and data-quality states used for maintenance review."),
    "rules": ("ApplicationComponent", "Functional", "Condition analytics", "Uses speed-adjusted references and consecutive-sample rules to assess drive condition at the cell."),
    "local": ("ApplicationComponent", "Functional", "Local console", "Shows the current readings and alerts and stays available during an uplink outage."),
    "portal": ("ApplicationComponent", "Functional", "Plant dashboard", "Shows stored trends and data freshness across cells."),
    "operator": ("BusinessRole", "Business", "Maintenance technician", "Reviews evidence before deciding whether an inspection is needed."),
    "review": ("BusinessProcess", "Business", "Review drive alert", "Acknowledges the alert, compares the evidence with recent operation and makes an inspection decision."),
    "dispatch": ("BusinessProcess", "Business", "Schedule inspection", "Creates or updates a work order after the technician confirms that inspection is required."),
    "orders": ("BusinessObject", "Business", "Work order", "Records the drive, supporting evidence, responsible team and inspection outcome."),
}

# Relationship type, source, target, connector label, description, access mode.
RELATIONS = {
    "controls": ("Association", "plc", "drive", "Local control", "The PLC retains direct local drive control and interlocks.", None),
    "reads": ("Flow", "plc", "gateway", "OPC UA", "Read-only movement of measured values and status from PLC to gateway.", None),
    "publish": ("Flow", "gateway", "broker", "MQTT", "Gateway publishes timestamped feature packets or replays buffered packets.", None),
    "consume": ("Flow", "broker", "ingest", "Samples", "The plant service consumes packets and checks identity and quality.", None),
    "append": ("Access", "ingest", "history", "Write", "Persists accepted telemetry and prevents duplicate writes.", "Write"),
    "query": ("Access", "portal", "history", "Read", "Reads timestamped trends and the last update for each drive.", "Read"),
    "score": ("Flow", "gateway", "rules", "Local features", "Supplies valid feature samples to the cell's condition analytics.", None),
    "record": ("Access", "rules", "condition", "Write", "Updates the condition or stale-data status for the drive.", "Write"),
    "observe": ("Access", "local", "condition", "Read", "Reads the current condition and data-quality state.", "Read"),
    "alert": ("Flow", "rules", "local", "Alerts", "Sends current alerts with the drive identifier and supporting values.", None),
    "assignment": ("Assignment", "operator", "review", "Performs", "Assigns responsibility for reviewing the drive alert to a maintenance technician.", None),
    "localview": ("Serving", "local", "review", "Live evidence", "Supports the review with current condition and local alerts.", None),
    "plantview": ("Serving", "portal", "review", "Trend evidence", "Supports the review with history and freshness information.", None),
    "decision": ("Triggering", "review", "dispatch", "If confirmed", "Starts maintenance planning only when the technician confirms an inspection is needed.", None),
    "workorder": ("Access", "dispatch", "orders", "Write", "Creates or updates the maintenance work order.", "Write"),
}

LAYERS = ("Business", "Functional", "Information", "Communication", "Integration", "Asset")
COLORS = {
    "Business": (248, 231, 189), "Functional": (215, 236, 228),
    "Information": (219, 233, 248), "Communication": (221, 229, 248),
    "Integration": (235, 231, 240), "Asset": (232, 234, 237),
}

OVERVIEW = {
    key: (192 + 240 * column, 28 + 97 * row, 198, 56)
    for row, layer in enumerate(LAYERS)
    for column, key in enumerate(key for key, entry in ELEMENTS.items() if entry[1] == layer)
}

VIEWS = {
    "rami": (
        "RAMI 4.0 layer mapping",
        "Maps the cell architecture to six RAMI 4.0 layers. The scope extends from field and control devices through the station to plant maintenance.",
        OVERVIEW,
        (),
    ),
    "telemetry": (
        "Telemetry and local control",
        "Shows the telemetry path from the cell to plant history and the local health path. The PLC retains conveyor control.",
        {
            "plc": (34, 45, 193, 65), "gateway": (285, 45, 193, 65),
            "broker": (536, 45, 193, 65), "ingest": (787, 45, 193, 65),
            "drive": (34, 210, 193, 65), "rules": (285, 210, 193, 65),
            "local": (536, 210, 193, 65), "history": (787, 210, 193, 65),
            "condition": (397, 368, 221, 65), "portal": (787, 368, 193, 65),
        },
        ("controls", "reads", "publish", "consume", "append", "query", "score", "alert", "record", "observe"),
    ),
    "maintenance": (
        "Maintenance decision and work order",
        "Shows who reviews an alert, which application views support the review and how a confirmed decision becomes a work order.",
        {
            "operator": (36, 45, 210, 64), "review": (398, 45, 210, 64),
            "dispatch": (753, 45, 210, 64), "local": (225, 228, 213, 64),
            "portal": (550, 228, 191, 64), "orders": (753, 342, 210, 64),
        },
        ("assignment", "localview", "plantview", "decision", "workorder"),
    ),
}


def child(parent, tag, content=None, **attributes):
    node = ET.SubElement(parent, f"{{{AM}}}{tag}", attributes)
    node.text = content
    return node


def typed(parent, tag, type_name, **attributes):
    return child(parent, tag, **{f"{{{XSI}}}type": type_name, **attributes})


def paint(node, rgb):
    styling = child(node, "style")
    child(styling, "fillColor", **dict(zip(("r", "g", "b"), map(str, rgb), strict=True)))
    child(styling, "lineColor", r="41", g="49", b="61")
    add_font(styling)


def add_font(style):
    child(child(style, "font", name="Calibri", size="12"), "color", r="0", g="0", b="0")


def bounds(x, y, w, h):
    return dict(zip(("x", "y", "w", "h"), map(str, (x, y, w, h)), strict=True))


def model_tree():
    model = ET.Element(
        f"{{{AM}}}model",
        {"identifier": "m-conveyor-lu3", f"{{{XSI}}}schemaLocation":
         f"{AM} https://www.opengroup.org/xsd/archimate/3.1/archimate3_Diagram.xsd"},
    )
    child(model, "name", "RAMI 4.0 conveyor cell architecture")
    child(model, "documentation", "Model of a two-drive conveyor cell and its plant maintenance services.")
    elements = child(model, "elements")
    for key, (kind, layer, name, description) in ELEMENTS.items():
        part = typed(elements, "element", kind, identifier=f"e-{key}")
        child(part, "name", name)
        child(part, "documentation", description)
        prop = child(child(part, "properties"), "property", propertyDefinitionRef="p-rami-layer")
        child(prop, "value", layer)

    relationships = child(model, "relationships")
    for key, (kind, source, target, label, description, access) in RELATIONS.items():
        optional = {"accessType": access} if access else {}
        relation = typed(relationships, "relationship", kind, identifier=f"r-{key}",
                         source=f"e-{source}", target=f"e-{target}", **optional)
        child(relation, "name", label)
        child(relation, "documentation", description)

    definition = child(child(model, "propertyDefinitions"), "propertyDefinition",
                       identifier="p-rami-layer", type="string")
    child(definition, "name", "RAMI 4.0 layer")

    diagrams = child(child(model, "views"), "diagrams")
    for key, (name, description, layout, connections) in VIEWS.items():
        view = typed(diagrams, "view", "Diagram", identifier=f"v-{key}")
        child(view, "name", name)
        child(view, "documentation", description)
        if key == "rami":
            for idx, layer in enumerate(LAYERS):
                marker = typed(view, "node", "Label", identifier=f"n-{key}-label-{idx}",
                               **bounds(24, 28 + idx * 97, 146, 56))
                child(marker, "label", layer)
                add_font(child(marker, "style"))
        for node, geometry in layout.items():
            occurrence = typed(view, "node", "Element", identifier=f"n-{key}-{node}", elementRef=f"e-{node}",
                               **bounds(*geometry))
            paint(occurrence, COLORS[ELEMENTS[node][1]])
        for connection in connections:
            _, src, dst, _, _, _ = RELATIONS[connection]
            assert src in layout and dst in layout
            line = typed(view, "connection", "Relationship", identifier=f"c-{key}-{connection}",
                         source=f"n-{key}-{src}", target=f"n-{key}-{dst}", relationshipRef=f"r-{connection}")
            add_font(child(line, "style"))
    return ET.ElementTree(model)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("conveyor-model.xml"))
    args = parser.parse_args()
    xml = model_tree()
    ET.indent(xml, "  ")
    xml.write(args.output, encoding="utf-8", xml_declaration=True)
    print(f"{args.output}: {len(ELEMENTS)} elements, {len(RELATIONS)} relationships, {len(VIEWS)} views")


if __name__ == "__main__":
    main()
