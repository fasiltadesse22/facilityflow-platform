"""E03: disposable Maven build, test selection and failure controls."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]

def run(root, label, *args, success=True, diagnostic=None):
    command = ["sh", "./mvnw", "-B", "-ntp", *args]
    print("\nE03 CONTROL:", label, flush=True)
    print("$", " ".join(command), flush=True)
    env = dict(os.environ)
    for name in ("MAVEN_ARGS", "MAVEN_OPTS", "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "JDK_JAVAC_OPTIONS", "_JAVA_OPTIONS"):
        env.pop(name, None)
    result = subprocess.run(command, cwd=root, env=env, text=True, capture_output=True, timeout=180)
    print(result.stdout, end="")
    print(result.stderr, end="")
    print("exit =", result.returncode, flush=True)
    assert (result.returncode == 0) == success, label
    if diagnostic: assert diagnostic in result.stdout + result.stderr, label

def reports(root):
    result = {}
    for path in sorted((root / "target/surefire-reports").glob("TEST-*.xml")):
        suite = ET.parse(path).getroot()
        counts = tuple(int(suite.attrib[x]) for x in ("tests", "failures", "errors", "skipped"))
        result[suite.attrib["name"]] = counts
        print("REPORT", path.name, "tests/failures/errors/skipped =", counts)
        for case in suite.findall("testcase"):
            print("CASE", case.attrib["name"])
            failure = case.find("failure")
            if failure is not None:
                print("FAILURE", failure.attrib.get("message"))
                print(failure.text or "")
    if not result: print("REPORT none")
    return result

def check(root, expected):
    actual = reports(root)
    totals = tuple(sum(v[i] for v in actual.values()) for i in range(4))
    assert totals == expected, (totals, expected)

def main():
    with tempfile.TemporaryDirectory(prefix="facilityflow-e03-") as temp:
        root = Path(temp)
        for name in ("pom.xml", "mvnw"):
            shutil.copy2(ROOT / name, root / name)
        for name in (".mvn", "src"):
            shutil.copytree(ROOT / name, root / name)
        run(root, "wrapper metadata", "--version", diagnostic="Apache Maven 3.9.15")
        run(root, "selected test", "clean", "test", "-Dtest=FacilityFlowTest")
        check(root, (1, 0, 0, 0))
        run(root, "full suite", "clean", "test")
        check(root, (2, 0, 0, 0))
        test = root / "src/test/java/com/facilityflow/FacilityFlowTest.java"
        original_test = test.read_text()
        changed = original_test.replace('"FacilityFlow: ready to learn"', '"intentionally wrong expectation"')
        assert changed != original_test
        test.write_text(changed)
        run(root, "assertion fails after compilation", "clean", "test", success=False, diagnostic="intentionally wrong expectation")
        check(root, (2, 1, 0, 0))
        test.write_text(original_test)
        run(root, "correct assertion and rerun", "clean", "test")
        check(root, (2, 0, 0, 0))
        source = root / "src/main/java/com/facilityflow/FacilityFlow.java"
        original_source = source.read_text()
        source.write_text(original_source + "\nthis is deliberately invalid Java;\n")
        run(root, "compile failure with stale report", "test", success=False, diagnostic="COMPILATION ERROR")
        check(root, (2, 0, 0, 0))  # old reports, not evidence for this invocation
        run(root, "clean compile failure", "clean", "test", success=False, diagnostic="COMPILATION ERROR")
        check(root, (0, 0, 0, 0))
        source.write_text(original_source)
        run(root, "skip execution is not a green test", "clean", "test", "-DskipTests")
        check(root, (0, 0, 0, 0))
        assert (root / "target/test-classes/com/facilityflow/FacilityFlowTest.class").exists()
        run(root, "unmatched test selection", "clean", "test", "-Dtest=NonexistentTest", success=False, diagnostic="No tests matching pattern")
        check(root, (0, 0, 0, 0))
        run(root, "final clean full regression", "clean", "test")
        check(root, (2, 0, 0, 0))
        print("E03 PASS: selected/full, assertion failure/repair, stale/clean compile failure, skipped/unmatched, final regression")

if __name__ == "__main__":
    main()
