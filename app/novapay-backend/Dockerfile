# Multi-stage build for NovaPay banking backend.
# The container runs as unprivileged user novapay (UID 10001).
# Writeable directories (/app/tmp, /app/logs) are pre-created for compatibility
# with Kubernetes readOnlyRootFilesystem security context.

# Build Stage
FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /workspace

# Install build dependencies
RUN apk add --no-cache curl

# Copy maven wrapper and pom definition
COPY pom.xml mvnw ./
COPY .mvn .mvn

# Copy source tree and compile
COPY src src
RUN chmod +x ./mvnw && ./mvnw clean package -DskipTests=true

# Runtime Stage
FROM eclipse-temurin:21-jre-alpine AS runner

# Security: Apply latest Alpine OS security patches without retaining package cache
RUN apk upgrade --no-cache

# Security: Create unprivileged system group & user (UID/GID 10001)
RUN addgroup -g 10001 -S novapay && \
    adduser -u 10001 -S novapay -G novapay

WORKDIR /app

# Ensure proper ownership of working directories and temp space
RUN mkdir -p /app/tmp /app/logs && \
    chown -R novapay:novapay /app

# Copy artifact from builder stage
COPY --from=builder /workspace/target/*.jar /app/app.jar

USER 10001:10001

EXPOSE 8080 8081

# Default container HTTP port matches EXPOSE, Kubernetes Service, and CI smoke probes.
ENV SERVER_PORT=8080

# Production JVM Performance & Security Flags
ENV JAVA_OPTS="-XX:+UseG1GC -XX:MaxRAMPercentage=75.0 -XX:+ExitOnOutOfMemoryError -Djava.security.egd=file:/dev/./urandom"

ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar /app/app.jar"]
