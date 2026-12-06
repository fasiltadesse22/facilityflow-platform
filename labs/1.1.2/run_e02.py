"""E02: real Java 25 compiler/launcher namespace and JPMS controls."""
import os
from pathlib import Path
import subprocess
import tempfile

def run(root, *args, ok=True, output=None, diagnostic=None):
    print("$", " ".join(args), flush=True)
    env = dict(os.environ)
    for key in ("CLASSPATH", "JDK_JAVA_OPTIONS", "JDK_JAVAC_OPTIONS", "JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS"):
        env.pop(key, None)
    result = subprocess.run(args, cwd=root, env=env, text=True, capture_output=True, timeout=30)
    print("exit =", result.returncode)
    if result.stdout: print("stdout:", result.stdout.rstrip())
    if result.stderr: print("stderr:", result.stderr.rstrip())
    assert (result.returncode == 0) == ok, args
    if output is not None: assert result.stdout.strip() == output, result.stdout
    if diagnostic is not None: assert diagnostic in (result.stdout + result.stderr), (result.stdout, result.stderr)
    return result

def put(root, path, content):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding="utf-8")

def tree(root, folder):
    print("tree:", folder)
    for file in sorted((root / folder).rglob("*.class")):
        print(file.relative_to(root))

def main():
    with tempfile.TemporaryDirectory(prefix="facilityflow-e02-") as tmp:
        root = Path(tmp)
        for folder in ("lib", "app", "negative", "mods", "module-negative"):
            (root / folder).mkdir()
        # Explicit source path deliberately does not match its declared package.
        put(root, "loose/Resource.java", 'package booking.api; public class Resource { public static String label() { return "booking"; } }')
        put(root, "src/audit/api/Resource.java", 'package audit.api; public class Resource { public static String label() { return "audit"; } }')
        put(root, "src/booking/api/Internal.java", 'package booking.api; class Internal {}')
        put(root, "src/client/Main.java", 'package client; import booking.api.Resource; public class Main { public static void main(String[] args) { System.out.println(Resource.label() + ":" + audit.api.Resource.label()); } }')
        print("source: loose/Resource.java declares booking.api.Resource")
        run(root, "javac", "--release", "25", "-d", "lib", "loose/Resource.java", "src/audit/api/Resource.java", "src/booking/api/Internal.java")
        assert (root/"lib/booking/api/Resource.class").is_file()
        tree(root, "lib")
        run(root, "javac", "--release", "25", "-cp", "lib/booking/api", "-d", "negative", "src/client/Main.java", ok=False, diagnostic="does not exist")
        run(root, "javac", "--release", "25", "-cp", "lib", "-d", "app", "src/client/Main.java")
        tree(root, "app")
        cp = os.pathsep.join(("app", "lib"))
        run(root, "java", "-cp", cp, "client.Main", output="booking:audit")
        run(root, "java", "-cp", os.pathsep.join(("app/client", "lib")), "client.Main", ok=False, diagnostic="Could not find or load main class")
        run(root, "java", "-cp", "app", "client.Main", ok=False, diagnostic="NoClassDefFoundError")
        run(root, "java", "-cp", cp, "client.Main", output="booking:audit")
        put(root, "src/client/Conflict.java", 'package client; import booking.api.*; import audit.api.*; class Conflict { Resource resource; }')
        run(root, "javac", "-cp", "lib", "-d", "negative", "src/client/Conflict.java", ok=False, diagnostic="ambiguous")
        put(root, "src/client/ExplicitConflict.java", 'package client; import booking.api.Resource; import audit.api.Resource; class ExplicitConflict {}')
        run(root, "javac", "-cp", "lib", "-d", "negative", "src/client/ExplicitConflict.java", ok=False)
        put(root, "src/client/Denied.java", 'package client; import booking.api.Internal; class Denied { Internal item; }')
        run(root, "javac", "-cp", "lib", "-d", "negative", "src/client/Denied.java", ok=False, diagnostic="not public")
        # Named modules: exported API, concealed public implementation and readable dependency.
        put(root, "modules/booking.lib/module-info.java", "module booking.lib { exports booking.api; }")
        put(root, "modules/booking.lib/booking/api/Resource.java", 'package booking.api; public class Resource { public static String label() { return "module-api"; } }')
        put(root, "modules/booking.lib/booking/internal/Secret.java", 'package booking.internal; public class Secret { public static String label() { return "internal"; } }')
        put(root, "modules/client.app/module-info.java", "module client.app { requires booking.lib; }")
        put(root, "modules/client.app/client/Main.java", 'package client; import booking.api.Resource; public class Main { public static void main(String[] args) { System.out.println(Resource.label() + ":" + Main.class.getModule().isNamed()); } }')
        run(root, "javac", "--release", "25", "--module-source-path", "modules", "-d", "mods", "-m", "booking.lib,client.app")
        tree(root, "mods")
        run(root, "java", "--module-path", "mods", "-m", "client.app/client.Main", output="module-api:true")
        run(root, "java", "--module-path", "mods/client.app", "-m", "client.app/client.Main", ok=False, diagnostic="Module booking.lib not found")
        run(root, "java", "-cp", os.pathsep.join(("mods/client.app", "mods/booking.lib")), "client.Main", output="module-api:false")
        put(root, "denied/client.app/module-info.java", "module client.app { requires booking.lib; }")
        put(root, "denied/client.app/client/Denied.java", 'package client; import booking.internal.Secret; class Denied { String s = Secret.label(); }')
        run(root, "javac", "--module-path", "mods/booking.lib", "--module-source-path", "denied", "-d", "module-negative", "-m", "client.app", ok=False, diagnostic="does not export")
        put(root, "unreadable/client.app/module-info.java", "module client.app {}")
        put(root, "unreadable/client.app/client/Main.java", 'package client; import booking.api.Resource; class Main { String s = Resource.label(); }')
        run(root, "javac", "--module-path", "mods/booking.lib", "--module-source-path", "unreadable", "-d", "module-negative", "-m", "client.app", ok=False)
        run(root, "java", "--module-path", "mods", "-m", "client.app/client.Main", output="module-api:true")
        print("E02 PASS: package mapping, imports, compile/runtime roots, missing dependency, name conflicts, package visibility, named/unnamed modules, requires/exports")

if __name__ == "__main__":
    main()
