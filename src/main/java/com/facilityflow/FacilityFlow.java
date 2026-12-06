package com.facilityflow;

/** Minimal runnable baseline; no reservation behavior yet. */
public final class FacilityFlow {
    public static String startupMessage() {
        return "FacilityFlow: ready to learn";
    }

    public static void main(String[] args) {
        System.out.println(startupMessage());
    }
}
