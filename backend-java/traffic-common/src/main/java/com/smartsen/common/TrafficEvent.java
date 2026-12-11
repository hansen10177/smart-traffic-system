package com.smartsen.common;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/** 交通事件：事故 / 施工 / 抛锚 / 拥堵播报 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class TrafficEvent {
    private String eventId;
    private String type;
    private String roadName;
    private double lat;
    private double lng;
    private String status;
    private LocalDateTime occurredAt;
}
