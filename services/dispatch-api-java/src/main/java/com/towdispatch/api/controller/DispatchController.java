package com.towdispatch.api.controller;

import com.towdispatch.api.model.*;
import com.towdispatch.api.repository.*;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api")
public class DispatchController {

    private final TruckRepository truckRepo;
    private final JobRepository jobRepo;
    private final JobEventRepository eventRepo;

    public DispatchController(TruckRepository truckRepo, JobRepository jobRepo, JobEventRepository eventRepo) {
        this.truckRepo = truckRepo;
        this.jobRepo = jobRepo;
        this.eventRepo = eventRepo;
    }

    @GetMapping("/trucks")
    public List<Truck> listTrucks() {
        return truckRepo.findAll();
    }

    @GetMapping("/jobs")
    public List<Job> listJobs() {
        return jobRepo.findAll();
    }

    @PostMapping("/jobs")
    @ResponseStatus(HttpStatus.CREATED)
    @Transactional
    public Job createJob(@RequestBody Job job) {
        job.setStatus("PENDING");
        Job saved = jobRepo.save(job);
        eventRepo.save(new JobEvent(saved.getId(), "JOB_CREATED", Map.of(
                "customer", saved.getCustomerName(),
                "issue", saved.getIssueDesc()
        )));
        return saved;
    }

    @PatchMapping("/jobs/{jobId}/assign/{truckId}")
    @Transactional
    public Job assignTruck(@PathVariable UUID jobId, @PathVariable UUID truckId) {
        Job job = jobRepo.findById(jobId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Job not found"));
        Truck truck = truckRepo.findById(truckId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Truck not found"));

        if (!"AVAILABLE".equals(truck.getStatus())) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Truck is not AVAILABLE");
        }

        truck.setStatus("BUSY");
        truckRepo.save(truck);

        job.setTruckId(truck.getId());
        job.setStatus("ASSIGNED");
        Job updated = jobRepo.save(job);

        eventRepo.save(new JobEvent(job.getId(), "JOB_ASSIGNED", Map.of(
                "truck_id", truck.getId().toString(),
                "plate_number", truck.getPlateNumber()
        )));
        return updated;
    }

    @PatchMapping("/jobs/{jobId}/complete")
    @Transactional
    public Job completeJob(@PathVariable UUID jobId) {
        Job job = jobRepo.findById(jobId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Job not found"));

        if (job.getTruckId() != null) {
            truckRepo.findById(job.getTruckId()).ifPresent(truck -> {
                truck.setStatus("AVAILABLE");
                truckRepo.save(truck);
            });
        }

        job.setStatus("COMPLETED");
        Job updated = jobRepo.save(job);
        eventRepo.save(new JobEvent(job.getId(), "JOB_COMPLETED", Map.of("status", "COMPLETED")));
        return updated;
    }
}
