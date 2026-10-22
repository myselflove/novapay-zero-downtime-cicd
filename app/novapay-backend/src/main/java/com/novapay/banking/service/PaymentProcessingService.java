package com.novapay.banking.service;

import com.novapay.banking.dto.PaymentRequest;
import com.novapay.banking.dto.PaymentResponse;
import com.novapay.banking.model.Account;
import com.novapay.banking.model.PaymentTransaction;
import com.novapay.banking.repository.AccountRepository;
import com.novapay.banking.repository.PaymentTransactionRepository;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.Timer;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

@Service
public class PaymentProcessingService {

    private final AccountRepository accountRepository;
    private final PaymentTransactionRepository transactionRepository;
    private final Counter paymentSuccessCounter;
    private final Counter paymentFailureCounter;
    private final Timer paymentProcessingTimer;

    public PaymentProcessingService(AccountRepository accountRepository,
                                  PaymentTransactionRepository transactionRepository,
                                  Counter paymentSuccessCounter,
                                  Counter paymentFailureCounter,
                                  Timer paymentProcessingTimer) {
        this.accountRepository = accountRepository;
        this.transactionRepository = transactionRepository;
        this.paymentSuccessCounter = paymentSuccessCounter;
        this.paymentFailureCounter = paymentFailureCounter;
        this.paymentProcessingTimer = paymentProcessingTimer;
    }

    @Transactional
    public PaymentResponse processPayment(PaymentRequest request) {
        return paymentProcessingTimer.record(() -> {
            // 1. Idempotency Check
            Optional<PaymentTransaction> existing = transactionRepository.findByIdempotencyKey(request.idempotencyKey());
            if (existing.isPresent()) {
                PaymentTransaction tx = existing.get();
                return new PaymentResponse(
                        tx.getTransactionReference(),
                        tx.getIdempotencyKey(),
                        tx.getStatus(),
                        tx.getAmount(),
                        tx.getCurrency(),
                        tx.getSourceAccount(),
                        tx.getDestinationAccount(),
                        tx.getCreatedAt(),
                        "Idempotent response: transaction previously processed"
                );
            }

            // 2. Fetch and Validate Source Account
            Optional<Account> sourceOpt = accountRepository.findByAccountNumber(request.sourceAccount());
            if (sourceOpt.isEmpty()) {
                paymentFailureCounter.increment();
                throw new IllegalArgumentException("Source account not found: " + request.sourceAccount());
            }

            Account source = sourceOpt.get();
            if (!"ACTIVE".equalsIgnoreCase(source.getStatus())) {
                paymentFailureCounter.increment();
                throw new IllegalStateException("Source account is not active");
            }

            if (source.getBalance().compareTo(request.amount()) < 0) {
                paymentFailureCounter.increment();
                throw new IllegalStateException("Insufficient funds in source account");
            }

            // 3. Fetch Destination Account
            Optional<Account> destOpt = accountRepository.findByAccountNumber(request.destinationAccount());
            if (destOpt.isEmpty()) {
                paymentFailureCounter.increment();
                throw new IllegalArgumentException("Destination account not found: " + request.destinationAccount());
            }
            Account destination = destOpt.get();

            // 4. Atomic Balance Transfer
            source.setBalance(source.getBalance().subtract(request.amount()));
            destination.setBalance(destination.getBalance().add(request.amount()));
            accountRepository.save(source);
            accountRepository.save(destination);

            // 5. Record Transaction
            String txRef = "NP-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
            PaymentTransaction transaction = new PaymentTransaction(
                    txRef,
                    request.idempotencyKey(),
                    request.sourceAccount(),
                    request.destinationAccount(),
                    request.amount(),
                    request.currency(),
                    request.paymentType(),
                    "SUCCESS"
            );
            transactionRepository.save(transaction);
            paymentSuccessCounter.increment();

            return new PaymentResponse(
                    txRef,
                    request.idempotencyKey(),
                    "SUCCESS",
                    request.amount(),
                    request.currency(),
                    request.sourceAccount(),
                    request.destinationAccount(),
                    Instant.now(),
                    "Payment processed successfully under zero-downtime banking engine"
            );
        });
    }

    @Transactional(readOnly = true)
    public Optional<Account> getAccountByNumber(String accountNumber) {
        return accountRepository.findByAccountNumber(accountNumber);
    }
}
