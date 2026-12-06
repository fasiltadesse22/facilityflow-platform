# FacilityFlow

Independent Java/Spring engineering project, currently a minimal plain Java baseline through Part 1.1.2. No booking, persistence, HTTP or Spring yet.

## Reproduce
Use Java 25 (CI selects Temurin 25; exact patch/build reported by the actual run), Maven 3.9.x and Python 3 for the isolated E01 harness. Maven compiler and Surefire plugins and JUnit dependency are pinned in pom.xml. Maven executable and JDK patch are not exact-pinned yet; use the recorded CI versions for a closest reproduction. Wrapper intentionally deferred until build-depth part 1.1.3, using verified Maven equivalent.

```sh
java -version
javac -version
mvn -version
mvn -B -ntp clean verify
java -cp target/classes com.facilityflow.FacilityFlow
python3 labs/1.1.1/run_e01.py
python3 labs/1.1.2/run_e02.py
```

E01 uses an automatically removed temporary directory, never changes application source. Predict outputs before running; inspect exit codes and stdout/stderr. Scope and verification evidence are in the academy's lesson/provenance; this README is not a claim that CI has passed.

Academy: https://github.com/fasiltadesse22/java-spring-engineering-academy. Next part: build feedback and debugging boundaries.

E02 exercises namespaces and JPMS in disposable directories; FacilityFlow remains a single Maven project on the classpath. See [ADR-0002](docs/decisions/ADR-0002-package-boundaries.md).
