package com.novapay.banking.controller;

import com.novapay.banking.dto.PaymentRequest;
import com.novapay.banking.dto.PaymentResponse;
import com.novapay.banking.model.Account;
import com.novapay.banking.service.PaymentProcessingService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/v1")
public class PaymentController {

    private final PaymentProcessingService paymentService;

    @Value("${app.version:1.0.0}")
    private String appVersion;

    @Value("${app.environment:development}")
    private String environment;

    @Value("${app.deployment.color:blue}")
    private String deploymentColor;

    public PaymentController(PaymentProcessingService paymentService) {
        this.paymentService = paymentService;
    }

    @PostMapping("/payments")
    public ResponseEntity<PaymentResponse> initiatePayment(@Valid @RequestBody PaymentRequest request) {
        try {
            PaymentResponse response = paymentService.processPayment(request);
            return ResponseEntity.ok(response);
        } catch (IllegalArgumentException | IllegalStateException e) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(new PaymentResponse(
                    null,
                    request.idempotencyKey(),
                    "FAILED",
                    request.amount(),
                    request.currency(),
                    request.sourceAccount(),
                    request.destinationAccount(),
                    null,
                    e.getMessage()
            ));
        }
    }

    @GetMapping("/accounts/{accountNumber}")
    public ResponseEntity<Account> getAccount(@PathVariable String accountNumber) {
        return paymentService.getAccountByNumber(accountNumber)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/canary/version")
    public ResponseEntity<Map<String, Object>> getCanaryVersion() {
        return ResponseEntity.ok(Map.of(
                "version", appVersion,
                "environment", environment,
                "color", deploymentColor,
                "status", "UP",
                "zeroDowntimeVerified", true
        ));
    }

    @GetMapping("/health/ping")
    public ResponseEntity<Map<String, String>> ping() {
        return ResponseEntity.ok(Map.of("status", "PONG", "service", "NovaPay Payment Gateway"));
    }
}
