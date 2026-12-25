"""Writes each leaflet as a text file, with its labels next to it, into the folder files/. Then you copy the folder to S3."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
(HERE / "files").mkdir(exist_ok=True)
for page in json.loads((HERE.parent / "assistant/leaflets.json").read_text()):
    labels = {"title": page["title"], "clinic": page["clinic"],
              "valid_from": int(page["valid_from"].replace("-", "")),
              "valid_to": int((page["valid_to"] or "9999-12-31").replace("-", ""))}
    (HERE / "files" / f"{page['id']}.txt").write_text(page["text"] + "\n")
    (HERE / "files" / f"{page['id']}.txt.metadata.json").write_text(json.dumps({"metadataAttributes": labels}, indent=1) + "\n")
print("wrote", len(list((HERE / "files").glob("*.txt"))), "leaflets")
