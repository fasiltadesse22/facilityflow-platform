"""E01: isolated compiler/launcher experiment. No persistent generated artifacts."""
import pathlib
import subprocess
import tempfile
import struct
import sys

def run(args, cwd, success=True, stdout=None, stderr_contains=None):
    print("$", " ".join(str(x) for x in args), flush=True)
    r = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=30)
    print("exit =", r.returncode)
    if r.stdout: print("stdout:", r.stdout.rstrip())
    if r.stderr: print("stderr:", r.stderr.rstrip())
    if (r.returncode == 0) != success:
        raise AssertionError("unexpected exit: " + str(r.returncode))
    if stdout is not None and r.stdout.strip() != stdout:
        raise AssertionError("unexpected stdout: " + repr(r.stdout))
    if stderr_contains is not None and stderr_contains not in r.stderr:
        raise AssertionError("missing diagnostic: " + stderr_contains)
    return r

def write(path, text):
    path.write_text(text, encoding="utf-8")

def main():
    with tempfile.TemporaryDirectory(prefix="facilityflow-e01-") as directory:
        root = pathlib.Path(directory)
        out = root / "classes"
        out.mkdir()
        run(["java", "-version"], root)
        run(["javac", "-version"], root)
        src = root / "Probe.java"
        def program(value):
            return 'public class Probe { public static void main(String[] args) { System.out.println("' + value + ':" + args[0]); } }'
        write(src, program("v1"))
        run(["javac", "--release", "25", "-d", "classes", "Probe.java"], root)
        artifact = out / "Probe.class"
        raw = artifact.read_bytes()
        magic, minor, major = struct.unpack(">IHH", raw[:8])
        assert magic == 0xCAFEBABE and major == 69
        print("artifact: classes/Probe.class; magic=CAFEBABE; minor=", minor, "; major=", major, sep="")
        run(["java", "-cp", "classes", "Probe", "booking"], root, stdout="v1:booking")
        write(src, program("v2"))
        run(["java", "-cp", "classes", "Probe", "booking"], root, stdout="v1:booking")
        run(["javac", "--release", "25", "-d", "classes", "Probe.java"], root)
        run(["java", "-cp", "classes", "Probe", "booking"], root, stdout="v2:booking")
        write(root / "Broken.java", "public class Broken { int x = ; }")
        run(["javac", "-d", "classes", "Broken.java"], root, success=False)
        assert not (out / "Broken.class").exists()
        print("artifact absent: classes/Broken.class")
        write(root / "WrongType.java", 'public class WrongType { int x = "text"; }')
        run(["javac", "-d", "classes", "WrongType.java"], root, success=False)
        assert not (out / "WrongType.class").exists()
        write(root / "NoEntry.java", "public class NoEntry { public static int main(String[] args) { return 0; } }")
        run(["javac", "-d", "classes", "NoEntry.java"], root)
        assert (out / "NoEntry.class").exists()
        run(["java", "-cp", "classes", "NoEntry"], root, success=False)
        run(["java", "-cp", "classes", "Absent"], root, success=False, stderr_contains="ClassNotFoundException")
        run(["javac", "--release", "999", "Probe.java"], root, success=False)
        write(root / "Crash.java", 'public class Crash { public static void main(String[] args) { System.err.println("entered main"); throw new IllegalStateException("intentional E01"); } }')
        run(["javac", "-d", "classes", "Crash.java"], root)
        run(["java", "-cp", "classes", "Crash"], root, success=False, stderr_contains="entered main")
        write(root / "Compact.java", 'void main() { System.out.println("compact entry"); }')
        run(["javac", "--release", "25", "-d", "classes", "Compact.java"], root)
        run(["java", "-cp", "classes", "Compact"], root, stdout="compact entry")
        print("E01 PASS: compile, stale/recompile, syntax/type failures, missing entry/class, invalid release, runtime exception, Java 25 compact entry")

if __name__ == "__main__":
    main()
