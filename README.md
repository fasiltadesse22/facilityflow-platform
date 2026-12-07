# FacilityFlow

Minimal plain Java application through Part 1.1.4. No booking, Spring, HTTP or persistence yet.

## Reproduce

Use JDK 25 and Python 3. Apache Maven Wrapper 3.3.4 (only-script) selects Maven 3.9.15, downloaded from Maven Central on first use. JDK patch, OS, dependency cache and remaining lifecycle defaults are not pinned; CI records actual versions. Wrapper distribution URL is pinned, but no independently verified SHA-256 was available, so distribution checksum pinning is a documented limitation. POSIX wrapper/lab verified in CI; Windows wrapper supplied upstream but not exercised here.

```sh
java -version
javac -version
./mvnw -version
./mvnw -B -ntp clean verify
python3 labs/1.1.3/check_required_reports.py
java -cp target/classes com.facilityflow.FacilityFlow
python3 labs/1.1.1/run_e01.py
python3 labs/1.1.2/run_e02.py
python3 labs/1.1.3/run_e03.py
python3 labs/1.1.4/run_e04.py
```

Use `./mvnw -Dtest=FacilityFlowTest test` for focused feedback, not as a replacement for full regression. Windows: `mvnw.cmd clean verify`. E01–E04 use temporary directories; E03 requires a POSIX shell and intentionally runs failing builds only in a copy. Inspect exit status and fresh target/surefire-reports XML. Never infer current success from old reports.

Local debugger exercise (not an automated gate): `jdb -classpath target/classes -sourcepath src/main/java com.facilityflow.FacilityFlow`; stop in com.facilityflow.FacilityFlow.startupMessage, run, where, step, cont.

Academy: https://github.com/fasiltadesse22/java-spring-engineering-academy. See ADR-0003. Next: floating-point, decimal arithmetic and precision contracts.

E04 checks numeric bounds and isolated compile failures. See [numeric boundary policy](docs/decisions/ADR-0004-numeric-boundaries.md).
