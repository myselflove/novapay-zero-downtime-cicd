package com.novapay.banking.config;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MetricsConfig {

    @Bean
    public Counter paymentSuccessCounter(MeterRegistry registry) {
        return Counter.builder("novapay_payment_requests_total")
                .tag("status", "success")
                .description("Total successful payments processed by NovaPay")
                .register(registry);
    }

    @Bean
    public Counter paymentFailureCounter(MeterRegistry registry) {
        return Counter.builder("novapay_payment_failures_total")
                .tag("status", "failure")
                .description("Total failed payments in NovaPay")
                .register(registry);
    }

    @Bean
    public Timer paymentProcessingTimer(MeterRegistry registry) {
        return Timer.builder("novapay_payment_latency_seconds")
                .description("Payment end-to-end processing latency")
                .publishPercentiles(0.5, 0.9, 0.95, 0.99)
                .register(registry);
    }
}
