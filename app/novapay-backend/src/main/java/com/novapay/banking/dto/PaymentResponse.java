package com.novapay.banking.dto;

import java.math.BigDecimal;
import java.time.Instant;

public record PaymentResponse(
    String transactionReference,
    String idempotencyKey,
    String status,
    BigDecimal amount,
    String currency,
    String sourceAccount,
    String destinationAccount,
    Instant timestamp,
    String message
) {}
