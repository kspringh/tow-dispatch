// repository/JobEventRepository.java
package com.towdispatch.api.repository;
import com.towdispatch.api.model.JobEvent;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;

public interface JobEventRepository extends JpaRepository<JobEvent, UUID> {}
