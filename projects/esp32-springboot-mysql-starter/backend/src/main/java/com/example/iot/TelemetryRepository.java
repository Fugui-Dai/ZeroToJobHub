package com.example.iot;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class TelemetryRepository {
  private final JdbcTemplate jdbc;

  public TelemetryRepository(JdbcTemplate jdbc) {
    this.jdbc = jdbc;
  }

  public boolean verifyDeviceToken(String deviceId, String rawToken) {
    if (deviceId == null || rawToken == null || rawToken.isBlank()) {
      return false;
    }
    List<byte[]> rows =
        jdbc.query(
            "SELECT token_hash FROM iot_device WHERE device_id = ? AND enabled = 1 LIMIT 1",
            (rs, rowNum) -> rs.getBytes("token_hash"),
            deviceId);
    if (rows.isEmpty()) {
      return false;
    }
    byte[] actualHash = sha256(rawToken);
    return MessageDigest.isEqual(rows.get(0), actualHash);
  }

  /** Returns true when inserted, false when skipped due to duplicate (device_id, sample_id). */
  public boolean insertIdempotent(TelemetryRequest req, Instant reportedAt) {
    int updated =
        jdbc.update(
            "INSERT IGNORE INTO iot_telemetry "
                + "(device_id, sample_id, temp_c, humidity, rssi, reported_at) "
                + "VALUES (?, ?, ?, ?, ?, ?)",
            req.deviceId(),
            req.sampleId(),
            req.tempC(),
            req.humidity(),
            req.rssi(),
            Timestamp.from(reportedAt));
    return updated > 0;
  }

  public List<Map<String, Object>> findLatest(String deviceId, int limit) {
    int safeLimit = Math.max(1, Math.min(limit, 100));
    return jdbc.queryForList(
        "SELECT id, device_id, sample_id, temp_c, humidity, rssi, reported_at, received_at "
            + "FROM iot_telemetry WHERE device_id = ? "
            + "ORDER BY reported_at DESC, id DESC LIMIT ?",
        deviceId,
        safeLimit);
  }

  private static byte[] sha256(String value) {
    try {
      return MessageDigest.getInstance("SHA-256")
          .digest(value.getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException e) {
      throw new IllegalStateException("SHA-256 unavailable", e);
    }
  }
}
