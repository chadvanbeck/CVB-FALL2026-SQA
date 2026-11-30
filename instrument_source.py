from pathlib import Path

METHODS = {
    "parser.py": [
        "checkIfWeirdYAML", "keyMiner", "getKeyRecursively",
        "getValsFromKey", "checkIfValidHelm", "update_json_paths",
        "getSingleDict4MultiDocs",
    ],
    "graphtaint.py": [
        "getYAMLFiles", "constructHelmString", "getValidTaints",
    ],
}

for filename, names in METHODS.items():
    path = Path(__file__).parent / filename
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    updated = []
    found = []

    for line in lines:
        function_start = line.split("(", 1)[0].strip()
        for name in names:
            if function_start == "def " + name:
                found.append(name)
                if not updated or updated[-1].strip() != "@forensic_trace":
                    updated.append("@forensic_trace\n")
                break
        updated.append(line)

    missing = [name for name in names if name not in found]
    if missing:
        raise ValueError("Function not found: " + ", ".join(missing))

    if not any(line.strip() == "from forensics import forensic_trace" for line in updated):
        for index, line in enumerate(updated):
            if line.strip() == "import os":
                updated.insert(index + 1, "from forensics import forensic_trace\n")
                break
        else:
            updated.insert(0, "from forensics import forensic_trace\n")

    path.write_text("".join(updated), encoding="utf-8")
    print(filename + ": " + str(len(names)) + " functions updated")

print("Total: 10 functions updated")
