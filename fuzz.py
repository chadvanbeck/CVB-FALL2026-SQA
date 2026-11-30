import json
import random
import string
import tempfile
from pathlib import Path

import graphtaint
import parser

TESTS = {
    "parser.checkIfWeirdYAML": parser.checkIfWeirdYAML,
    "parser.keyMiner": parser.keyMiner,
    "parser.getKeyRecursively": parser.getKeyRecursively,
    "parser.getValsFromKey": parser.getValsFromKey,
    "parser.checkIfValidHelm": parser.checkIfValidHelm,
    "parser.update_json_paths": parser.update_json_paths,
    "parser.getSingleDict4MultiDocs": parser.getSingleDict4MultiDocs,
    "graphtaint.getYAMLFiles": graphtaint.getYAMLFiles,
    "graphtaint.constructHelmString": graphtaint.constructHelmString,
    "graphtaint.getValidTaints": graphtaint.getValidTaints,
}

CASES_PER_METHOD = 80
random.seed(5710)


def random_text():
    characters = string.ascii_letters + string.digits + "_-./"
    return "".join(random.choices(characters, k=random.randint(1, 15)))


def make_input(name, number, folder):
    bad = number % 10 == 0
    word = random_text()

    if name == "parser.checkIfWeirdYAML":
        return (None,) if bad else ("/tmp/" + word + ".yaml",)
    if name == "parser.keyMiner":
        data = {"metadata": {"name": word}, "items": [word, number]}
        return (data, number) if bad else (data, word)
    if name == "parser.getKeyRecursively":
        data = {"metadata": {"name": word}, "count": number}
        return (word, None) if bad else (data, [])
    if name == "parser.getValsFromKey":
        data = {"metadata": {"name": word}, "items": [{"name": word}]}
        return (data, None, None) if bad else (data, "name", [])
    if name == "parser.checkIfValidHelm":
        return (None,) if bad else ("/charts/" + word + "/values.yaml",)
    if name == "parser.update_json_paths":
        return (None,) if bad else (["[0].metadata.name", ".spec." + word],)
    if name == "parser.getSingleDict4MultiDocs":
        data = [{"kind": "Pod", "name": word}, {"kind": "Deployment"}, None]
        return (None,) if bad else (data,)
    if name == "graphtaint.getYAMLFiles":
        return (None,) if bad else (folder,)
    if name == "graphtaint.constructHelmString":
        return ((word,),) if bad else ((word, "name", number),)
    if name == "graphtaint.getValidTaints":
        return ([number, word],) if bad else ([("template.yaml", ".Values." + word)],)


def check_result(name, result):
    if name in ["parser.checkIfWeirdYAML", "parser.checkIfValidHelm"]:
        return isinstance(result, bool)
    if name == "parser.keyMiner":
        return result is None or isinstance(result, list)
    if name == "parser.getSingleDict4MultiDocs":
        return isinstance(result, dict)
    if name == "graphtaint.constructHelmString":
        return isinstance(result, str)
    if name in ["parser.update_json_paths", "graphtaint.getYAMLFiles", "graphtaint.getValidTaints"]:
        return isinstance(result, list)
    return True


def main():
    folder = Path("evidence")
    folder.mkdir(exist_ok=True)
    results = []
    issues = []

    with tempfile.TemporaryDirectory() as temp:
        Path(temp, "sample.yaml").write_text("kind: Pod\n", encoding="utf-8")
        Path(temp, "another.yml").write_text("kind: Deployment\n", encoding="utf-8")

        for name, function in TESTS.items():
            passed = 0
            errors = 0

            for number in range(CASES_PER_METHOD):
                args = make_input(name, number, temp)
                input_type = "invalid" if number % 10 == 0 else "valid"

                try:
                    value = function(*args)
                    if input_type == "valid" and not check_result(name, value):
                        raise AssertionError("Unexpected return type")
                    passed += 1
                except Exception as error:
                    errors += 1
                    issues.append({
                        "method": name,
                        "test": number + 1,
                        "input_type": input_type,
                        "error": type(error).__name__,
                    })

            results.append({"method": name, "tests": CASES_PER_METHOD, "passed": passed, "errors": errors})
            print(name + ": " + str(passed) + " passed, " + str(errors) + " exceptions")

    report = {"total_methods": len(TESTS), "total_tests": len(TESTS) * CASES_PER_METHOD,
              "results": results, "exceptions": issues}
    (folder / "fuzz_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = ["SQA Fuzzing Results", "Methods tested: " + str(len(TESTS)),
             "Test cases: " + str(len(TESTS) * CASES_PER_METHOD), ""]
    for result in results:
        lines.append(result["method"] + ": " + str(result["passed"]) + " passed, " + str(result["errors"]) + " exceptions")
    lines.append("")
    lines.append("Exceptions from invalid inputs are not automatically bugs.")
    (folder / "fuzz_results.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Saved results to evidence/fuzz_results.txt and evidence/fuzz_results.json")


if __name__ == "__main__":
    main()
