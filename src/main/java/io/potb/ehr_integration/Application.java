package io.potb.ehr_integration;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.*;
import java.util.*;

@SpringBootApplication
@RestController
@RequestMapping("/api/v1/ehr")
public class Application {

    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok", "service", "ehr-integration");
    }

    @GetMapping("/patients/{patientId}")
    public Map<String, Object> getPatient(@PathVariable String patientId) {
        return Map.of(
            "resourceType", "Patient",
            "id", patientId,
            "status", "stub",
            "message", "Use fhir_client.py for live FHIR R4 calls"
        );
    }

    @GetMapping("/patients/{patientId}/diagnostic-reports")
    public Map<String, Object> getReports(@PathVariable String patientId) {
        return Map.of(
            "resourceType", "Bundle",
            "type", "searchset",
            "patientId", patientId,
            "entry", List.of()
        );
    }

    @PostMapping("/service-requests")
    public Map<String, Object> createServiceRequest(@RequestBody Map<String, Object> body) {
        return Map.of(
            "resourceType", "ServiceRequest",
            "id", UUID.randomUUID().toString(),
            "status", "active",
            "payload", body
        );
    }
}
