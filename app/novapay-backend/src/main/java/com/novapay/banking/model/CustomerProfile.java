package com.novapay.banking.model;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(name = "customer_profiles")
public class CustomerProfile {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "customer_id", unique = true, nullable = false, length = 50)
    private String customerId;

    @Column(name = "full_name", nullable = false, length = 100)
    private String fullName;

    // Plaintext email (legacy column during V2.0 Expand phase)
    @Column(name = "email", length = 100)
    private String email;

    // Encrypted email for RBI and PCI-DSS compliance (added in V2.0 Expand phase)
    @Column(name = "encrypted_email")
    private byte[] encryptedEmail;

    @Column(name = "phone_masked", nullable = false, length = 20)
    private String phoneMasked;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt = Instant.now();

    public CustomerProfile() {}

    public CustomerProfile(String customerId, String fullName, String email, byte[] encryptedEmail, String phoneMasked) {
        this.customerId = customerId;
        this.fullName = fullName;
        this.email = email;
        this.encryptedEmail = encryptedEmail;
        this.phoneMasked = phoneMasked;
        this.createdAt = Instant.now();
    }

    public Long getId() { return id; }
    public String getCustomerId() { return customerId; }
    public void setCustomerId(String customerId) { this.customerId = customerId; }
    public String getFullName() { return fullName; }
    public void setFullName(String fullName) { this.fullName = fullName; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public byte[] getEncryptedEmail() { return encryptedEmail; }
    public void setEncryptedEmail(byte[] encryptedEmail) { this.encryptedEmail = encryptedEmail; }
    public String getPhoneMasked() { return phoneMasked; }
    public void setPhoneMasked(String phoneMasked) { this.phoneMasked = phoneMasked; }
    public Instant getCreatedAt() { return createdAt; }
}
