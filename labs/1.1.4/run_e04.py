"""E04 isolated compile/run and negative language controls."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
def run(root, args, ok=True):
    print("$", " ".join(args), flush=True)
    env = dict(os.environ)
    for key in ("CLASSPATH", "JDK_JAVA_OPTIONS", "JDK_JAVAC_OPTIONS", "JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS"):
        env.pop(key, None)
    p = subprocess.run(args, cwd=root, env=env, text=True, capture_output=True, timeout=30)
    print(p.stdout, end="")
    print(p.stderr, end="")
    print("exit =", p.returncode)
    assert (p.returncode == 0) == ok, args
    return p

def main():
    with tempfile.TemporaryDirectory(prefix="facilityflow-e04-") as tmp:
        root = Path(tmp)
        shutil.copy2(HERE / "NumericProbe.java", root)
        run(root, ["javac", "--release", "25", "-d", "classes", "NumericProbe.java"])
        result = run(root, ["java", "-cp", "classes", "NumericProbe"])
        assert "E04 JAVA PASS: 54 checks" in result.stdout
        controls = {
            "BadAssignment": "class BadAssignment { byte a=120,b=10; byte c=a+b; }",
            "BadConstant": "class BadConstant { byte a=128; }",
            "BadBoolean": "class BadBoolean { int a=(int)true; }",
            "BadLiteral": "class BadLiteral { long x=2147483648; }",
            "BadFloatLiteral": "class BadFloatLiteral { float x=1.0; }",
        }
        for name, source in controls.items():
            path = root / (name + ".java")
            path.write_text(source, encoding="utf-8")
            run(root, ["javac", "--release", "25", "-d", "classes", path.name], ok=False)
            assert not (root / "classes" / (name + ".class")).exists()
            print("NEGATIVE CONTROL PASS:", name)
        print("E04 PASS: 54 runtime assertions and 5 negative compilation controls")
if __name__ == "__main__":
    main()
