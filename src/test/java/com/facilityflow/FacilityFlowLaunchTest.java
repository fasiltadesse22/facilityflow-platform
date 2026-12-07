package com.facilityflow;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Tests the real entry point in a separate JVM, without replacing global System.out. */
class FacilityFlowLaunchTest {
    @Test
    void mainEmitsExpectedMessageAndExitsSuccessfully() throws Exception {
        Path java = Path.of(System.getProperty("java.home"), "bin",
                System.getProperty("os.name").startsWith("Windows") ? "java.exe" : "java");
        Path classes = Path.of("target", "classes").toAbsolutePath();
        Process process = new ProcessBuilder(java.toString(), "-cp", classes.toString(),
                "com.facilityflow.FacilityFlow").start();
        try {
            assertTrue(process.waitFor(10, TimeUnit.SECONDS), "entry point timed out");
            String stdout = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            String stderr = new String(process.getErrorStream().readAllBytes(), StandardCharsets.UTF_8);
            assertEquals(0, process.exitValue(), stderr);
            assertEquals("FacilityFlow: ready to learn" + System.lineSeparator(), stdout);
            assertEquals("", stderr);
        } finally {
            if (process.isAlive()) process.destroyForcibly();
        }
    }
}
