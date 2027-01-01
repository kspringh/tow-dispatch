package com.towdispatch.api.model;

import jakarta.persistence.*;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;
import java.time.OffsetDateTime;
import java.util.Map;
import java.util.UUID;

@Entity
@Table(name = "job_events")
public class JobEvent {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "job_id", nullable = false)
    private UUID jobId;

    @Column(name = "event_type", nullable = false)
    private String eventType;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(columnDefinition = "jsonb")
    private Map<String, Object> payload;

    @Column(name = "created_at")
    private OffsetDateTime createdAt = OffsetDateTime.now();

    public JobEvent() {}

    public JobEvent(UUID jobId, String eventType, Map<String, Object> payload) {
        this.jobId = jobId;
        this.eventType = eventType;
        this.payload = payload;
    }

    public UUID getId() { return id; }
    public UUID getJobId() { return jobId; }
    public String getEventType() { return eventType; }
    public Map<String, Object> getPayload() { return payload; }
    public OffsetDateTime getCreatedAt() { return createdAt; }
}
