package com.example.iot;

import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;

public record TelemetryRequest(
    @NotBlank @Size(max = 64) String deviceId,
    @NotBlank @Size(max = 36) String sampleId,
    @NotNull @DecimalMin("-40.0") @DecimalMax("85.0") BigDecimal tempC,
    @NotNull @DecimalMin("0.0") @DecimalMax("100.0") BigDecimal humidity,
    @NotNull @Min(-127) @Max(20) Integer rssi) {}
