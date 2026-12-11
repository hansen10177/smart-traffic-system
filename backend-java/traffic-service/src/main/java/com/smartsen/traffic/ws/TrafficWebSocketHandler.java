package com.smartsen.traffic.ws;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartsen.common.RoadStatus;
import com.smartsen.traffic.service.TrafficDataService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;

import java.io.IOException;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** 每 3 秒向大屏推送态势快照 */
@Slf4j
@Component
@RequiredArgsConstructor
public class TrafficWebSocketHandler extends TextWebSocketHandler {
    private final Map<String, WebSocketSession> sessions = new ConcurrentHashMap<>();
    private final TrafficDataService dataService;
    private final ObjectMapper mapper = new ObjectMapper();
    { mapper.findAndRegisterModules(); }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) {
        sessions.put(session.getId(), session);
        log.info("WS connected: {}", session.getId());
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        sessions.remove(session.getId());
    }

    @Scheduled(fixedDelay = 3000)
    public void push() {
        RoadStatus.Snapshot snapshot = dataService.snapshot();
        TextMessage msg;
        try { msg = new TextMessage(mapper.writeValueAsBytes(snapshot)); }
        catch (IOException e) { log.error("serialize snapshot failed", e); return; }
        sessions.values().removeIf(s -> {
            if (!s.isOpen()) return true;
            try { s.sendMessage(msg); } catch (IOException e) { return true; }
            return false;
        });
    }
}
