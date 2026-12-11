package com.smartsen.traffic.controller;

import com.smartsen.common.ApiResponse;
import com.smartsen.common.RoadStatus;
import com.smartsen.common.TrafficEvent;
import com.smartsen.traffic.service.TrafficDataService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;
import org.springframework.web.client.RestTemplate;

@RestController
@RequestMapping("/traffic")
@RequiredArgsConstructor
@CrossOrigin(originPatterns = "*")
public class TrafficController {
    private final TrafficDataService dataService;
    private final RestTemplate restTemplate = new RestTemplate();

    /** 大屏态势总览 */
    @GetMapping("/snapshot")
    public ApiResponse<RoadStatus.Snapshot> snapshot() {
        return ApiResponse.ok(dataService.snapshot());
    }

    /** 地图路段着色 */
    @GetMapping("/roads")
    public ApiResponse<List<RoadStatus>> roads() {
        return ApiResponse.ok(dataService.snapshot().getRoads());
    }

    /** 实时事件流 */
    @GetMapping("/events")
    public ApiResponse<List<TrafficEvent>> events(@RequestParam(defaultValue = "8") int size) {
        List<TrafficEvent> list = java.util.stream.IntStream.range(0, size)
                .mapToObj(i -> dataService.randomEvent()).collect(Collectors.toList());
        return ApiResponse.ok(list);
    }

    /** 聚合 Python AI 服务的拥堵预测（体现双语言协作） */
    @GetMapping("/forecast")
    public ApiResponse<Object> forecast(@RequestParam(defaultValue = "24") int hours) {
        String aiBase = System.getenv().getOrDefault("AI_BASE", "http://127.0.0.1:8000");
        Object result = restTemplate.getForObject(aiBase + "/forecast?hours=" + hours, Object.class);
        return ApiResponse.ok(result);
    }
}
