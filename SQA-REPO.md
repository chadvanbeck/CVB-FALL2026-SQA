# Software Quality Assurance Project Report

**Course:** COMP 5710 - Software Quality Assurance, Fall 2026  
**Team:** CVB  
**Team member:** Chad Van Beck  
**GitHub repository:** https://github.com/chadvanbeck/CVB-FALL2026-SQA

## 1. Project overview

For this project, I worked with SLI-KUBE, a Python project that checks Kubernetes configuration files for security problems. My goal was to add software quality assurance features to the existing code. I added fuzz testing, forensic logging, and automated tests through GitHub Actions.

I used the provided starter project and kept the original project documentation in `README-UPSTREAM.md`.

## 2. Fuzz testing

I created `fuzz.py` to test 10 functions from `parser.py` and `graphtaint.py`. I chose functions that handle configuration paths, dictionaries, lists, and Helm data. The script makes random strings and test inputs, and it also sends invalid inputs to see whether a function raises an exception.

I used 80 cases per function, for **800 total test cases**. The random seed was `5710`, so the same cases can be run again.

| Function | What I tested | Cases | Calls without exceptions | Exceptions |
|---|---|---:|---:|---:|
| `parser.checkIfWeirdYAML` | YAML-like paths and `None` | 80 | 72 | 8 |
| `parser.keyMiner` | Finding values inside nested dictionaries | 80 | 80 | 0 |
| `parser.getKeyRecursively` | Finding keys in dictionaries and other values | 80 | 80 | 0 |
| `parser.getValsFromKey` | Finding values by key in nested data | 80 | 80 | 0 |
| `parser.checkIfValidHelm` | Helm-like paths and `None` | 80 | 72 | 8 |
| `parser.update_json_paths` | Lists of JSON paths and `None` | 80 | 72 | 8 |
| `parser.getSingleDict4MultiDocs` | Lists of YAML document dictionaries and `None` | 80 | 72 | 8 |
| `graphtaint.getYAMLFiles` | Temporary folders containing YAML files and `None` | 80 | 72 | 8 |
| `graphtaint.constructHelmString` | Three-part tuples and incomplete tuples | 80 | 72 | 8 |
| `graphtaint.getValidTaints` | Lists of template matches and malformed lists | 80 | 72 | 8 |
| **Total** | | **800** | **744** | **56** |

The script recorded **744 calls that finished without exceptions** and **56 calls that raised exceptions**. The exceptions happened during the deliberately invalid input cases. I used basic return-type checks for some functions, but a call without an exception does not prove the function is correct.

The script saves the summary in `evidence/fuzz_results.txt` and the detailed results in `evidence/fuzz_results.json`.

## 3. Forensic logging

I added forensic logging to the same 10 existing functions. Seven are in `parser.py` and three are in `graphtaint.py`.

I used `forensics.py` to save a record when a function starts, finishes, or raises an error. `instrument_source.py` adds the `@forensic_trace` decorator to the selected functions.

Each log record includes:

- A UTC timestamp
- The Python function name
- A status such as `started`, `finished`, or `error`
- The error type when an exception happens

The logs do not include the full function inputs or returned values. This helps avoid writing passwords or other sensitive data to a log.

The local forensic log had **2,432 entries**: 1,216 `started`, 1,160 `finished`, and 56 `error` records. Some functions call themselves recursively, so there were more function-start events than the 800 direct fuzz test cases.

The log is saved as `evidence/forensics.jsonl`.

## 4. Continuous integration with GitHub Actions

I updated `.github/workflows/python.build.yml` to use GitHub Actions. The workflow runs on pushes and pull requests to `main`, and it can also be started manually.

The workflow:

1. Checks out the repository.
2. Sets up Python 3.11.
3. Installs the YAML dependency.
4. Runs `python fuzz.py`.
5. Checks that `evidence/forensics.jsonl` is not empty.
6. Uploads the test logs as an artifact.

I verified that the `SQA Tests` workflow **completed successfully on November 30, 2026**. The run took about 16 seconds.

Successful run: https://github.com/chadvanbeck/CVB-FALL2026-SQA/actions/runs/46462630506

A successful workflow shows that the script ran and created logs. The current workflow does not fail simply because invalid inputs raised exceptions, so those findings still need manual review.

## 5. Bugs and errors found

The fuzzing run recorded 56 exceptions, all from inputs that were intentionally invalid:

| Function | Exception | Count |
|---|---|---:|
| `parser.checkIfWeirdYAML` | `TypeError` | 8 |
| `parser.checkIfValidHelm` | `TypeError` | 8 |
| `parser.update_json_paths` | `TypeError` | 8 |
| `parser.getSingleDict4MultiDocs` | `TypeError` | 8 |
| `graphtaint.getYAMLFiles` | `TypeError` | 8 |
| `graphtaint.constructHelmString` | `ValueError` | 8 |
| `graphtaint.getValidTaints` | `TypeError` | 8 |

For example, calling `parser.checkIfValidHelm(None)` produces a `TypeError`, because that function expects a string path. An incomplete tuple passed to `graphtaint.constructHelmString` causes a `ValueError`.

These results show that several functions do not handle malformed input gracefully. I did **not** confirm any incorrect results from the normal input cases, so I am reporting these as input-handling findings rather than confirmed logic bugs.

To improve the code, I would check input types and tuple lengths before processing them, or document the expected input types more clearly.

## 6. Evidence

The following files contain the results from the actual runs:

- [`fuzz.py`](fuzz.py) - Fuzzing code
- [`forensics.py`](forensics.py) - Forensic logger
- [`instrument_source.py`](instrument_source.py) - Script used to modify the 10 methods
- [`evidence/fuzz_results.txt`](evidence/fuzz_results.txt) - Summary of the 800 tests
- [`evidence/fuzz_results.json`](evidence/fuzz_results.json) - Detailed exception records
- [`evidence/forensics.jsonl`](evidence/forensics.jsonl) - Forensic events
- [`evidence/actions_success.png`](evidence/actions_success.png) - Screenshot of the successful GitHub Actions run
- [`evidence/fuzz_execution.png`](evidence/fuzz_execution.png) - Screenshot of local fuzz testing
- [`evidence/forensics_execution.png`](evidence/forensics_execution.png) - Screenshot of local forensic output

The GitHub Actions run is also available at the link in Section 4.

## 7. Lessons learned

This project helped me understand how testing and logging work together. Fuzz testing is useful because it can quickly try a lot of different inputs that I might not think of when testing manually. I also learned that an exception is not always a confirmed bug, especially when the input is invalid.

The forensic logs made it easier to see which functions ran and which ones raised errors. I learned to record useful details without logging the actual input data.

GitHub Actions was useful because the tests run again when code is pushed. It also made me pay attention to dependencies and Python versions so the tests would work in a clean environment.

## 8. Issues and future improvements

The starter project had example credentials in some YAML test files, so I replaced the flagged token examples with placeholders before uploading to GitHub.

If I continued the project, I would add more tests that check expected output values, handle bad input more clearly, and make the GitHub workflow fail for unexpected problems while still recording expected invalid-input errors. I would also test more of the full SLI-KUBE scanner, not only the 10 selected functions.

## 9. Completion and Reproduction

All coding tasks are complete. I implemented fuzzing for 10 methods, added forensic logging to 10 methods, and verified GitHub Actions.

The fuzzing code is in fuzz.py. The logging code is in forensics.py, and the modified methods are in parser.py and graphtaint.py.

To reproduce the testing on Windows with Python 3.11:

1. Clone the GitHub repository.
2. Open PowerShell in the project folder.
3. Run the following commands:

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install "ruamel.yaml>=0.17,<0.19"
    .\.venv\Scripts\python.exe fuzz.py

4. Open evidence/fuzz_results.txt to see the results.
5. Open evidence/forensics.jsonl to see the forensic logs.

The GitHub Actions workflow also runs the fuzzing script automatically whenever code is pushed to main.

