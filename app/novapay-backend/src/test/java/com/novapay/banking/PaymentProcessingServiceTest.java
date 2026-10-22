package com.novapay.banking;

import com.novapay.banking.dto.PaymentRequest;
import com.novapay.banking.dto.PaymentResponse;
import com.novapay.banking.model.Account;
import com.novapay.banking.repository.AccountRepository;
import com.novapay.banking.repository.PaymentTransactionRepository;
import com.novapay.banking.service.PaymentProcessingService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest
@ActiveProfiles("test")
public class PaymentProcessingServiceTest {

    @Autowired
    private PaymentProcessingService paymentService;

    @Autowired
    private AccountRepository accountRepository;

    @Autowired
    private PaymentTransactionRepository transactionRepository;

    @BeforeEach
    void setup() {
        transactionRepository.deleteAll();
        accountRepository.deleteAll();

        Account acc1 = new Account("ACC-1001", "CUST-001", new BigDecimal("10000.00"), "INR", "ACTIVE");
        Account acc2 = new Account("ACC-1002", "CUST-002", new BigDecimal("2500.00"), "INR", "ACTIVE");
        accountRepository.save(acc1);
        accountRepository.save(acc2);
    }

    @Test
    @DisplayName("Should successfully transfer funds between accounts")
    void testSuccessfulPayment() {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-12345",
                "ACC-1001",
                "ACC-1002",
                new BigDecimal("1500.00"),
                "INR",
                "UPI"
        );

        PaymentResponse response = paymentService.processPayment(request);

        assertNotNull(response);
        assertEquals("SUCCESS", response.status());
        assertEquals(new BigDecimal("1500.00"), response.amount());

        Account updatedSource = accountRepository.findByAccountNumber("ACC-1001").orElseThrow();
        Account updatedDest = accountRepository.findByAccountNumber("ACC-1002").orElseThrow();

        assertEquals(0, new BigDecimal("8500.00").compareTo(updatedSource.getBalance()));
        assertEquals(0, new BigDecimal("4000.00").compareTo(updatedDest.getBalance()));
    }

    @Test
    @DisplayName("Should return idempotent result on duplicate request")
    void testIdempotentDuplicatePayment() {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-DUP-999",
                "ACC-1001",
                "ACC-1002",
                new BigDecimal("500.00"),
                "INR",
                "IMPS"
        );

        PaymentResponse first = paymentService.processPayment(request);
        assertEquals("SUCCESS", first.status());

        PaymentResponse second = paymentService.processPayment(request);
        assertEquals("SUCCESS", second.status());
        assertEquals(first.transactionReference(), second.transactionReference());

        // Balance should have changed only once!
        Account updatedSource = accountRepository.findByAccountNumber("ACC-1001").orElseThrow();
        assertEquals(0, new BigDecimal("9500.00").compareTo(updatedSource.getBalance()));
    }

    @Test
    @DisplayName("Should fail when source account has insufficient balance")
    void testInsufficientBalancePayment() {
        PaymentRequest request = new PaymentRequest(
                "IDEMP-FAIL-BAL",
                "ACC-1001",
                "ACC-1002",
                new BigDecimal("999999.00"),
                "INR",
                "UPI"
        );

        assertThrows(IllegalStateException.class, () -> paymentService.processPayment(request));
    }
}
