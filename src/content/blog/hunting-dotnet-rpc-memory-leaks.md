---
title: "Hunting Production Memory Leaks in Custom .NET RPC Layers"
description: "Diagnosing and fixing multi-gigabyte RSS growth caused by per-call HttpClient instantiation and socket pinning in a custom .NET RPC transport."
pubDate: 2026-09-16
tags: ["dotnet", "performance", "debugging", "networking", "memory-leak"]
category: "Software Engineering"
featured: false
referencedStatuses: ["k5t9x3p"]
---

Few production bugs drain engineering morale faster than a slow memory leak that only reproduces under real institutional traffic. Staging looks flat. Unit tests pass in milliseconds. Yet every 48 to 72 hours, production worker nodes climb steadily toward their memory ceiling until OOM kills or forced recycles interrupt long-running analytics jobs.

That was the exact symptom inside a custom .NET RPC layer bridging web APIs and high-throughput calculation workers.

## The Symptoms: Managed Heap Looked Fine, Process RSS Kept Climbing

When we captured initial GC dumps during an incident, the managed Gen 0/1/2 heap sizes looked surprisingly modest. Yet OS-level resident set size (RSS) and private bytes marched upward continuously.

### Why Managed Heap Metrics Mislead You

When `PrivateBytes` diverges sharply from `Gen 2 Heap Size`, look for one of three culprits:

1. **Pinned `byte[]` buffers** fragmenting the Large Object Heap (LOH) during async I/O.
2. **Unmanaged handles, TLS contexts, and `ServicePoint` / `Socket` tables** retained by unclosed HTTP handlers.
3. **Timer or event-handler closures** keeping entire request graphs rooted inside static registries.

## Finding the Root Cause in the RPC Client Factory

Tracing `dotnet-counters` and inspecting `HttpMessageHandler` allocations in a production dump revealed thousands of orphaned `HttpClient` and `HttpClientHandler` instances per hour.

Each RPC invocation instantiated a fresh `HttpClient` wrapped in a `using` block, a classic .NET anti-pattern:

```csharp
// Anti-pattern: allocates a new handler + socket pool + TLS session per call
public async Task<RpcResponse> InvokeAsync(RpcRequest req, CancellationToken ct)
{
    using var client = new HttpClient { Timeout = TimeSpan.FromSeconds(30) };
    using var response = await client.PostAsJsonAsync(_endpoint, req, ct);
    return await response.Content.ReadFromJsonAsync<RpcResponse>(cancellationToken: ct);
}
```

### What Actually Leaks Under `using (new HttpClient())`

> [!ERROR]
> Disposing `HttpClient` per request does not immediately reclaim underlying TCP sockets (`TIME_WAIT`), and under sustained concurrency, allocating fresh `HttpClientHandler` / `SslStream` chains pins receive buffers, retains `ServicePoint` metadata (in .NET Framework / legacy compat stacks), and forces repeated TLS handshakes that spike both CPU and non-paged memory.

## The Fix: Pooled `SocketsHttpHandler` and Connection Lifetime Tuning

Switching to a shared `IHttpClientFactory` backed by a tuned `SocketsHttpHandler` solved both the memory growth and socket exhaustion simultaneously:

```csharp
services.AddHttpClient<IRpcTransport, HttpRpcTransport>(client =>
{
    client.Timeout = TimeSpan.FromSeconds(30);
})
.ConfigurePrimaryHttpMessageHandler(() => new SocketsHttpHandler
{
    PooledConnectionLifetime = TimeSpan.FromMinutes(5),
    PooledConnectionIdleTimeout = TimeSpan.FromMinutes(2),
    MaxConnectionsPerServer = 128
});
```

Setting `PooledConnectionLifetime` is the key detail when using long-lived handlers: it ensures connections recycle periodically so DNS updates behind Azure load balancers take effect cleanly without ever recreating the underlying handler pool per request.

## Verification and Secondary Wins

After deploying the pooled transport:

- **Process RSS flattened completely** across multi-week uptime windows.
- **RPC P95 latency dropped noticeably** thanks to TLS session reuse and warm TCP connection pools.
- Combined with streaming serialization improvements in report generation, end-to-end report throughput improved by **~30%**.
