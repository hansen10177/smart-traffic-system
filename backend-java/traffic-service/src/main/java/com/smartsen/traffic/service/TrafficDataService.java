package com.smartsen.traffic.service;

import com.smartsen.common.RoadStatus;
import com.smartsen.common.TrafficEvent;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

/** 模拟数据生成器：后续替换为卡口/浮动车真实接入即可 */
@Service
public class TrafficDataService {
    private static final String[] ROADS = {"长安街中段","二环东路","三环北路","建国路","中关村大街","阜成门外大街","京藏高速辅路","朝阳门外大街"};
    private static final double BASE_LAT = 39.9087, BASE_LNG = 116.3975;
    private static final String[] EVT_TYPES = {"交通事故","道路施工","车辆抛锚","拥堵播报"};

    private final List<RoadStatus> roads = new ArrayList<>();

    public TrafficDataService() {
        for (int i = 0; i < ROADS.length; i++) {
            roads.add(new RoadStatus("R" + (i + 1), ROADS[i], "smooth", 1.0, 50,
                    BASE_LAT + (i - 4) * 0.006, BASE_LNG + (i - 4) * 0.02, LocalDateTime.now()));
        }
    }

    /** 每次调用让路况轻微漂移，模拟真实变化 */
    public synchronized RoadStatus.Snapshot snapshot() {
        Random r = ThreadLocalRandom.current();
        for (RoadStatus road : roads) {
            double idx = Math.max(1.0, Math.min(3.2, road.getCongestionIndex() + (r.nextDouble() - 0.5) * 0.3));
            road.setCongestionIndex(round(idx));
            road.setAvgSpeed(round(Math.max(12, 62 - idx * 16)));
            road.setLevel(idx > 2 ? "jam" : idx > 1.5 ? "slow" : "smooth");
            road.setUpdatedAt(LocalDateTime.now());
        }
        double avgIdx = roads.stream().mapToDouble(RoadStatus::getCongestionIndex).average().orElse(1);
        double avgSpeed = roads.stream().mapToDouble(RoadStatus::getAvgSpeed).average().orElse(0);
        return new RoadStatus.Snapshot(8000 + r.nextInt(1200), round(avgSpeed), round(avgIdx),
                r.nextInt(12) + 1, new ArrayList<>(roads), LocalDateTime.now());
    }

    public TrafficEvent randomEvent() {
        Random r = ThreadLocalRandom.current();
        return new TrafficEvent("E" + System.nanoTime(),
                EVT_TYPES[r.nextInt(EVT_TYPES.length)],
                ROADS[r.nextInt(ROADS.length)],
                BASE_LAT + (r.nextDouble() - 0.5) * 0.1,
                BASE_LNG + (r.nextDouble() - 0.5) * 0.18,
                "已派单处置", LocalDateTime.now());
    }

    private static double round(double v) { return Math.round(v * 100) / 100.0; }
}
