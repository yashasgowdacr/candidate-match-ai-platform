package local.experimental.ml;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.client.RestClientException;

import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@RestControllerAdvice
public class ApiExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(ApiExceptionHandler.class);
    @ExceptionHandler(RestClientException.class)
    ResponseEntity<Map<String, String>> upstream(RestClientException ex) {
        log.error("Returning 503 for upstream RestClientException: {}", causeChain(ex));
        return ResponseEntity.status(503).body(Map.of("error", "inference unavailable", "detail", ex.getMessage() == null ? "upstream request failed" : ex.getMessage()));
    }

    private static String causeChain(Throwable ex) {
        StringBuilder result = new StringBuilder();
        for (Throwable current = ex; current != null; current = current.getCause()) {
            if (result.length() > 0) result.append(" <- ");
            result.append(current.getClass().getName()).append(": ").append(current.getMessage());
        }
        return result.toString();
    }
}
