package local.experimental.ml;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.http.MediaType;

import java.net.http.HttpClient;
import java.time.Duration;
import java.util.Map;

@Service
public class PredictionClient {
    private static final Logger log = LoggerFactory.getLogger(PredictionClient.class);
    private final RestClient client;
    private final String baseUrl;

    @Autowired
    public PredictionClient(@Value("${ml.inference.base-url:http://127.0.0.1:8091}") String baseUrl,
                            RestClient.Builder builder) {
        String envUrl = System.getenv("ML_INFERENCE_BASE_URL");
        if (envUrl != null && !envUrl.isBlank()) baseUrl = envUrl;
        PredictionClient configured = new PredictionClient(baseUrl, builder, 5000);
        this.client = configured.client;
        this.baseUrl = configured.baseUrl;
        log.info("PredictionClient configured with inference base URL {}", this.baseUrl);
    }

    static PredictionClient withTimeout(String baseUrl, long timeoutMs) {
        return new PredictionClient(baseUrl, RestClient.builder(), timeoutMs);
    }

    private PredictionClient(String baseUrl, RestClient.Builder builder, long timeoutMs) {
        this.baseUrl = baseUrl.replaceAll("(?i)(https?://)([^/@]+):([^/@]+)@", "$1[redacted]@");
        HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofMillis(timeoutMs)).build();
        JdkClientHttpRequestFactory factory = new JdkClientHttpRequestFactory(http);
        factory.setReadTimeout(Duration.ofMillis(timeoutMs));
        this.client = builder.baseUrl(baseUrl).requestFactory(factory).build();
    }

    public PredictionResponse predict(@Valid PredictionRequest request) {
        String destination = baseUrl + "/v1/predictions";
        log.info("Forwarding prediction request to {}", destination);
        try {
            return client.post().uri("/v1/predictions").contentType(MediaType.APPLICATION_JSON)
                    .accept(MediaType.APPLICATION_JSON).body(request).retrieve().body(PredictionResponse.class);
        } catch (RestClientResponseException ex) {
            String body = ex.getResponseBodyAsString();
            throw new IllegalStateException("inference service returned HTTP " + ex.getStatusCode().value()
                    + (body == null || body.isBlank() ? " without a response body" : ": " + body), ex);
        }
    }

    String effectiveDestination() { return baseUrl + "/v1/predictions"; }

    public record PredictionRequest(@NotBlank String candidateText, @NotBlank String jobText) {}
    public record PredictionResponse(String label, Map<String, Double> probabilities,
                                     boolean experimental, boolean validatedForHiring,
                                     boolean humanReviewRequired, String modelArtifact) {}
}
