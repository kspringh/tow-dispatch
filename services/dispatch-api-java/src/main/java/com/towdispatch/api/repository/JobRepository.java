// repository/JobRepository.java
package com.towdispatch.api.repository;
import com.towdispatch.api.model.Job;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;

public interface JobRepository extends JpaRepository<Job, UUID> {}
