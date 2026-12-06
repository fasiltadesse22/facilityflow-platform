package com.facilityflow;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

class FacilityFlowTest {
    @Test
    void startupMessageIsStable() {
        assertEquals("FacilityFlow: ready to learn", FacilityFlow.startupMessage());
    }
}
