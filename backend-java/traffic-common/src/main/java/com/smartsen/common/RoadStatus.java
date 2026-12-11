package com.smartsen.common;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.List;

/** 路段实时状态：供大屏态势与地图着色使用 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class RoadStatus {
    private String roadId;
    private String roadName;
    /** smooth / slow / jam */
    private String level;
    private double congestionIndex;
    private double avgSpeed;
    private double lat;
    private double lng;
    private LocalDateTime updatedAt;

    /** 大屏一次性态势快照 */
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class Snapshot {
        private long vehicles;
        private double avgSpeed;
        private double congestionIndex;
        private int alarms;
        private List<RoadStatus> roads;
        private LocalDateTime timestamp;
    }
}
