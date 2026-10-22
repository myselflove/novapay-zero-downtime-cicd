package com.novapay.banking;

import com.novapay.banking.model.Account;
import com.novapay.banking.model.CustomerProfile;
import com.novapay.banking.model.PaymentTransaction;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.*;

public class ModelAndEntityTest {

    @Test
    @DisplayName("Test Account entity getters, setters, and constructors")
    void testAccountEntity() {
        Account acc = new Account();
        acc.setAccountNumber("ACC-TEST-1");
        acc.setCustomerId("CUST-999");
        acc.setBalance(new BigDecimal("1500.50"));
        acc.setCurrency("INR");
        acc.setStatus("ACTIVE");

        assertEquals("ACC-TEST-1", acc.getAccountNumber());
        assertEquals("CUST-999", acc.getCustomerId());
        assertEquals(new BigDecimal("1500.50"), acc.getBalance());
        assertEquals("INR", acc.getCurrency());
        assertEquals("ACTIVE", acc.getStatus());
        assertNull(acc.getId());
        assertNull(acc.getVersion());
    }

    @Test
    @DisplayName("Test CustomerProfile entity getters and setters including expand-contract fields")
    void testCustomerProfileEntity() {
        byte[] encrypted = "cipher-secret-bytes".getBytes();
        CustomerProfile cp = new CustomerProfile("CUST-101", "Priya Sharma", "priya@example.com", encrypted, "+91-98765-XXXXX");

        assertEquals("CUST-101", cp.getCustomerId());
        assertEquals("Priya Sharma", cp.getFullName());
        assertEquals("priya@example.com", cp.getEmail());
        assertArrayEquals(encrypted, cp.getEncryptedEmail());
        assertEquals("+91-98765-XXXXX", cp.getPhoneMasked());
        assertNotNull(cp.getCreatedAt());

        cp.setFullName("Priya S.");
        cp.setEmail("priya.new@example.com");
        byte[] reEncrypted = "new-cipher".getBytes();
        cp.setEncryptedEmail(reEncrypted);
        cp.setPhoneMasked("+91-99999-00000");
        cp.setCustomerId("CUST-102");

        assertEquals("Priya S.", cp.getFullName());
        assertEquals("priya.new@example.com", cp.getEmail());
        assertArrayEquals(reEncrypted, cp.getEncryptedEmail());
        assertEquals("+91-99999-00000", cp.getPhoneMasked());
        assertEquals("CUST-102", cp.getCustomerId());
    }

    @Test
    @DisplayName("Test PaymentTransaction entity getters and setters")
    void testPaymentTransactionEntity() {
        PaymentTransaction tx = new PaymentTransaction(
                "NP-REF-100",
                "IDEMP-100",
                "ACC-1",
                "ACC-2",
                new BigDecimal("500.00"),
                "INR",
                "UPI",
                "SUCCESS"
        );

        assertEquals("NP-REF-100", tx.getTransactionReference());
        assertEquals("IDEMP-100", tx.getIdempotencyKey());
        assertEquals("ACC-1", tx.getSourceAccount());
        assertEquals("ACC-2", tx.getDestinationAccount());
        assertEquals(new BigDecimal("500.00"), tx.getAmount());
        assertEquals("INR", tx.getCurrency());
        assertEquals("UPI", tx.getPaymentType());
        assertEquals("SUCCESS", tx.getStatus());
        assertNotNull(tx.getCreatedAt());

        tx.setStatus("FAILED");
        tx.setErrorMessage("Timeout occurred");
        assertEquals("FAILED", tx.getStatus());
        assertEquals("Timeout occurred", tx.getErrorMessage());
    }
}
