package com.novapay.banking;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.novapay.banking.dto.PaymentRequest;
import com.novapay.banking.model.Account;
import com.novapay.banking.repository.AccountRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@SuppressWarnings("null")
public class PaymentControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Autowired
    private AccountRepository accountRepository;

    @BeforeEach
    void setup() {
        accountRepository.deleteAll();
        accountRepository.save(new Account("ACC-2001", "CUST-009", new BigDecimal("5000.00"), "INR", "ACTIVE"));
        accountRepository.save(new Account("ACC-2002", "CUST-010", new BigDecimal("1000.00"), "INR", "ACTIVE"));
    }

    @Test
    @DisplayName("GET /api/v1/health/ping returns PONG status")
    void testPingEndpoint() throws Exception {
        mockMvc.perform(get("/api/v1/health/ping"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("PONG"));
    }

    @Test
    @DisplayName("GET /api/v1/canary/version returns version metadata")
    void testCanaryVersionEndpoint() throws Exception {
        mockMvc.perform(get("/api/v1/canary/version"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("UP"))
                .andExpect(jsonPath("$.zeroDowntimeVerified").value(true));
    }

    @Test
    @DisplayName("POST /api/v1/payments processes valid payment request")
    void testPaymentEndpoint() throws Exception {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-REST-001",
                "ACC-2001",
                "ACC-2002",
                new BigDecimal("250.00"),
                "INR",
                "UPI"
        );

        mockMvc.perform(post("/api/v1/payments")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("SUCCESS"))
                .andExpect(jsonPath("$.amount").value(250.00));
    }

    @Test
    @DisplayName("GET /api/v1/accounts/{accountNumber} returns account when found")
    void testGetAccountFound() throws Exception {
        mockMvc.perform(get("/api/v1/accounts/ACC-2001"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.accountNumber").value("ACC-2001"))
                .andExpect(jsonPath("$.balance").value(5000.00));
    }

    @Test
    @DisplayName("GET /api/v1/accounts/{accountNumber} returns 404 when not found")
    void testGetAccountNotFound() throws Exception {
        mockMvc.perform(get("/api/v1/accounts/ACC-NON-EXISTENT"))
                .andExpect(status().isNotFound());
    }

    @Test
    @DisplayName("POST /api/v1/payments returns 400 when account missing")
    void testPaymentAccountNotFound() throws Exception {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-MISSING-ACC",
                "ACC-DOES-NOT-EXIST",
                "ACC-2002",
                new BigDecimal("100.00"),
                "INR",
                "UPI"
        );

        mockMvc.perform(post("/api/v1/payments")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status").value("FAILED"));
    }

    @Test
    @DisplayName("POST /api/v1/payments returns 400 when amount is negative or invalid")
    void testPaymentNegativeAmountValidation() throws Exception {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-NEG-001",
                "ACC-2001",
                "ACC-2002",
                new BigDecimal("-50.00"),
                "INR",
                "UPI"
        );

        mockMvc.perform(post("/api/v1/payments")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isBadRequest());
    }
}
