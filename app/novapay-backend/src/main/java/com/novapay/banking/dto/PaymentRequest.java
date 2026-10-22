package com.novapay.banking.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import java.math.BigDecimal;

public record PaymentRequest(
    @NotBlank(message = "Idempotency key is required")
    String idempotencyKey,

    @NotBlank(message = "Source account is required")
    String sourceAccount,

    @NotBlank(message = "Destination account is required")
    String destinationAccount,

    @NotNull(message = "Amount is required")
    @Positive(message = "Amount must be strictly positive")
    BigDecimal amount,

    @NotBlank(message = "Currency is required")
    String currency,

    @NotBlank(message = "Payment type is required (UPI, IMPS, NEFT)")
    String paymentType
) {}
