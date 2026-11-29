package local.experimental.ml;

import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.client.RestClient;

import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class PredictionControllerRequestTest {
    @Test void postRequestInvokesConfiguredClient() throws Exception {
        HttpServer upstream = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        upstream.createContext("/v1/predictions", exchange -> {
            byte[] response = "{\"label\":\"high\",\"probabilities\":{\"high\":1.0},\"experimental\":true,\"validatedForHiring\":false,\"humanReviewRequired\":true,\"modelArtifact\":\"synthetic\"}".getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, response.length);
            exchange.getResponseBody().write(response);
            exchange.close();
        });
        upstream.start();
        PredictionClient client = new PredictionClient("http://127.0.0.1:" + upstream.getAddress().getPort(), RestClient.builder());
        MockMvc mvc = MockMvcBuilders.standaloneSetup(new PredictionController(client))
                .setControllerAdvice(new ApiExceptionHandler()).build();

        mvc.perform(post("/v1/predictions").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"candidateText\":\"candidate\",\"jobText\":\"job\"}"))
                .andExpect(status().isOk());
        upstream.stop(0);
    }
}
