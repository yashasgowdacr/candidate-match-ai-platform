package local.experimental.ml;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@RestController
@RequestMapping("/v1/predictions")
public class PredictionController {
    private static final Logger log = LoggerFactory.getLogger(PredictionController.class);
    private final PredictionClient client;

    public PredictionController(PredictionClient client) { this.client = client; }

    @PostMapping
    public PredictionClient.PredictionResponse predict(@Valid @RequestBody PredictionClient.PredictionRequest request) {
        log.info("PredictionController received POST /v1/predictions; invoking configured PredictionClient");
        return client.predict(request);
    }

    @GetMapping("/health")
    public ResponseEntity<String> health() { return ResponseEntity.ok("{\"status\":\"ok\"}"); }
}
