package com.novapay.banking;

import com.novapay.banking.model.Account;
import com.novapay.banking.repository.AccountRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

import java.math.BigDecimal;

@SpringBootApplication
public class NovaPayApplication {

    public static void main(String[] args) {
        SpringApplication.run(NovaPayApplication.class, args);
    }

    @Bean
    public CommandLineRunner initDemoAccounts(AccountRepository accountRepo) {
        return args -> {
            if (accountRepo.count() == 0) {
                accountRepo.save(new Account("ACC-1001", "CUST-001", new BigDecimal("50000.00"), "INR", "ACTIVE"));
                accountRepo.save(new Account("ACC-1002", "CUST-002", new BigDecimal("25000.00"), "INR", "ACTIVE"));
                accountRepo.save(new Account("50850201000", "CUST-003", new BigDecimal("100000.00"), "INR", "ACTIVE"));
            }
        };
    }
}

