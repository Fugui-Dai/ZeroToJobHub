package com.example.iot;

import jakarta.validation.Valid;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class TelemetryController {
  private final TelemetryRepository repo;

  public TelemetryController(TelemetryRepository repo) {
    this.repo = repo;
  }

  @GetMapping("/healthz")
  public Map<String, Object> healthz() {
    return Map.of("status", "ok", "ts", Instant.now().toString());
  }

  @PostMapping("/api/v1/telemetry")
  public ResponseEntity<Map<String, Object>> ingest(
      @RequestHeader(value = "X-Device-Token", required = false) String token,
      @Valid @RequestBody TelemetryRequest req) {
    if (!repo.verifyDeviceToken(req.deviceId(), token)) {
      return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
          .body(Map.of("error", "invalid_device_token"));
    }
    boolean inserted = repo.insertIdempotent(req, Instant.now());
    HttpStatus status = inserted ? HttpStatus.CREATED : HttpStatus.OK;
    return ResponseEntity.status(status)
        .body(
            Map.of(
                "ok", true,
                "deviceId", req.deviceId(),
                "sampleId", req.sampleId(),
                "replayed", !inserted));
  }

  @GetMapping("/api/v1/telemetry/latest")
  public ResponseEntity<Map<String, Object>> latest(
      @RequestHeader(value = "X-Device-Token", required = false) String token,
      @RequestParam String deviceId,
      @RequestParam(defaultValue = "10") int limit) {
    if (!repo.verifyDeviceToken(deviceId, token)) {
      return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
          .body(Map.of("error", "invalid_device_token"));
    }
    List<Map<String, Object>> items = repo.findLatest(deviceId, limit);
    return ResponseEntity.ok(Map.of("deviceId", deviceId, "count", items.size(), "items", items));
  }
}
