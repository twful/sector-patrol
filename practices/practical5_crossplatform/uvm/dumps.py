"""Write task-specific memory dumps in XML, CSV and JSON."""
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

def write_dump(task, path, memory, start, end):
    rows = memory.dump(start, end)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if task == 1:
        root = ET.Element("memory", start=str(start), end=str(end))
        for row in rows:
            ET.SubElement(root, "cell", address=str(row["address"]), value=str(row["value"]))
        ET.indent(root, space="  ")
        ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    elif task == 2:
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["address", "value"])
            writer.writeheader()
            writer.writerows(rows)
    elif task == 3:
        data = {"start": start, "end": end, "memory": rows}
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        raise ValueError(f"Unknown task: {task}")
    return rows
