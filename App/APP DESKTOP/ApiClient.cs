using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;

namespace Holokai.Admin;

internal sealed class ApiClient
{
    private readonly HttpClient _http;
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };

    public ApiClient(string baseUrl)
    {
        _http = new HttpClient { BaseAddress = new Uri(baseUrl.TrimEnd('/') + "/") };
        _http.Timeout = TimeSpan.FromSeconds(15);
    }

    public async Task LoginAsync(string email, string password)
    {
        using var response = await _http.PostAsync("api/v1/auth/login", new FormUrlEncodedContent(new Dictionary<string, string> { ["username"] = email, ["password"] = password }));
        var json = await response.Content.ReadAsStringAsync();
        EnsureSuccess(response, json);
        using var document = JsonDocument.Parse(json);
        var token = document.RootElement.TryGetProperty("access_token", out var value) ? value.GetString() : null;
        if (string.IsNullOrWhiteSpace(token)) throw new InvalidOperationException("La API no devolvió un token de acceso.");
        _http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
    }

    public async Task<JsonElement> GetAsync(string path)
    {
        using var response = await _http.GetAsync(path);
        var json = await response.Content.ReadAsStringAsync();
        EnsureSuccess(response, json);
        using var doc = JsonDocument.Parse(json);
        return doc.RootElement.Clone();
    }

    public async Task<JsonElement> SendAsync(HttpMethod method, string path, object? body = null)
    {
        using var request = new HttpRequestMessage(method, path);
        if (body is not null) request.Content = JsonContent.Create(body);
        var productRequest = path.TrimStart('/').StartsWith("api/v1/products", StringComparison.OrdinalIgnoreCase);
        var requestJson = productRequest && request.Content is not null
            ? await request.Content.ReadAsStringAsync()
            : null;
        using var response = await _http.SendAsync(request);
        var json = await response.Content.ReadAsStringAsync();
        if (productRequest && !response.IsSuccessStatusCode)
        {
            var detail = GetErrorDetail(json);
            throw new HttpRequestException(
                $"API {(int)response.StatusCode} ({response.ReasonPhrase})\n" +
                $"Endpoint: {method} {_http.BaseAddress}{path}\n" +
                $"JSON enviado: {requestJson ?? "(sin cuerpo)"}\n" +
                $"Respuesta: {detail}");
        }
        EnsureSuccess(response, json);
        using var doc = JsonDocument.Parse(string.IsNullOrWhiteSpace(json) ? "{}" : json);
        return doc.RootElement.Clone();
    }

    private static void EnsureSuccess(HttpResponseMessage response, string body)
    {
        if (response.IsSuccessStatusCode) return;
        var detail = GetErrorDetail(body);
        throw new HttpRequestException($"API {(int)response.StatusCode} ({response.ReasonPhrase}): {detail}");
    }

    private static string GetErrorDetail(string body)
    {
        string detail = body;
        try
        {
            using var parsed = JsonDocument.Parse(body);
            if (parsed.RootElement.TryGetProperty("detail", out var value))
                detail = value.ValueKind == JsonValueKind.String ? value.GetString() ?? body : value.ToString();
        }
        catch (JsonException) { }
        return detail;
    }
}
