package local.experimental.ml;

import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.web.client.RestClient;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

class PredictionClientFailureTest {
    private HttpServer server;
    @AfterEach void stop() { if (server != null) server.stop(0); }

    @Test void unavailableServiceIsReported() {
        PredictionClient client = new PredictionClient("http://127.0.0.1:1", RestClient.builder());
        assertThrows(RuntimeException.class, () -> client.predict(new PredictionClient.PredictionRequest("candidate", "job")));
    }

    @Test void timeoutIsReported() throws IOException {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/v1/predictions", exchange -> { try { Thread.sleep(1500); } catch (InterruptedException ignored) { Thread.currentThread().interrupt(); } });
        server.start();
        PredictionClient client = PredictionClient.withTimeout("http://127.0.0.1:" + server.getAddress().getPort(), 100);
        assertThrows(RuntimeException.class, () -> client.predict(new PredictionClient.PredictionRequest("candidate", "job")));
    }

    @Test void malformedUpstreamResponseIsReported() throws IOException {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/v1/predictions", exchange -> { byte[] body = "not-json".getBytes(); exchange.sendResponseHeaders(200, body.length); exchange.getResponseBody().write(body); exchange.close(); });
        server.start();
        PredictionClient client = new PredictionClient("http://127.0.0.1:" + server.getAddress().getPort(), RestClient.builder());
        assertThrows(RuntimeException.class, () -> client.predict(new PredictionClient.PredictionRequest("candidate", "job")));
    }

    @Test void realHttpSerializationAndDeserializationUsesPredictionContract() throws IOException {
        AtomicReference<String> contentType = new AtomicReference<>();
        AtomicReference<String> requestBody = new AtomicReference<>();
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/v1/predictions", exchange -> {
            contentType.set(exchange.getRequestHeaders().getFirst("Content-Type"));
            requestBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
            byte[] response = "{\"label\":\"high\",\"probabilities\":{\"high\":0.8,\"medium\":0.15,\"low\":0.05},\"experimental\":true,\"validatedForHiring\":false,\"humanReviewRequired\":true,\"modelArtifact\":\"frozen.joblib\"}".getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, response.length);
            exchange.getResponseBody().write(response);
            exchange.close();
        });
        server.start();

        PredictionClient client = new PredictionClient("http://127.0.0.1:" + server.getAddress().getPort(), RestClient.builder());
        PredictionClient.PredictionResponse result = client.predict(new PredictionClient.PredictionRequest("candidate text", "job text"));

        assertNotNull(result);
        assertEquals("high", result.label());
        assertEquals(0.8, result.probabilities().get("high"));
        assertEquals("application/json", contentType.get().split(";", 2)[0]);
        org.junit.jupiter.api.Assertions.assertTrue(requestBody.get().contains("\"candidateText\":\"candidate text\""));
        org.junit.jupiter.api.Assertions.assertTrue(requestBody.get().contains("\"jobText\":\"job text\""));
    }
}
