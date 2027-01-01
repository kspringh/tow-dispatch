// repository/TruckRepository.java
package com.towdispatch.api.repository;
import com.towdispatch.api.model.Truck;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;

public interface TruckRepository extends JpaRepository<Truck, UUID> {}
