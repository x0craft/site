---
shortId: "k5t9x3p"
pubDate: 2026-11-15T20:10:00Z
tags: ["dotnet", "performance", "debugging"]
pinned: false
relatedPost: "hunting-dotnet-rpc-memory-leaks"
---

Reminder for anyone maintaining legacy .NET RPC services: instantiating `HttpClient` per request doesn't just exhaust ephemeral ports (`TIME_WAIT`), its `ServicePoint` / handler chains can pin unmanaged buffers under heavy concurrency.

One `IHttpClientFactory` / singleton `SocketsHttpHandler` refactor fixed a multi-gigabyte RSS creep that eluded profiling for months.
