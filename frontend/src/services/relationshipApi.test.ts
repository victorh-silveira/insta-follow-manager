import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, relationshipApi } from "./relationshipApi";

describe("relationshipApi", () => {
  const originalEnv = process.env.NEXT_PUBLIC_API_URL;
  const originalWindow = globalThis.window;
  const fetchMock = vi.fn();

  beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    if (originalEnv === undefined) {
      delete process.env.NEXT_PUBLIC_API_URL;
    } else {
      process.env.NEXT_PUBLIC_API_URL = originalEnv;
    }
    if (originalWindow === undefined) {
      // @ts-expect-error test cleanup
      delete globalThis.window;
    } else {
      globalThis.window = originalWindow;
    }
    fetchMock.mockReset();
  });

  it("resolveApiBaseUrl uses default localhost when window is undefined", async () => {
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({ status: "ok" }),
    });
    const res = await relationshipApi.getHealth();
    expect(res).toEqual({ status: "ok" });
    expect(fetchMock).toHaveBeenCalledWith("http://localhost:8000/api/health", {
      headers: { "Content-Type": "application/json" },
    });
  });

  it("resolveApiBaseUrl honors NEXT_PUBLIC_API_URL when configured", async () => {
    process.env.NEXT_PUBLIC_API_URL = "https://api.example.com";
    vi.stubGlobal("window", { location: { protocol: "https:", hostname: "app.example.com" } });
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({ authenticated: true }),
    });
    const res = await relationshipApi.getAuthStatus();
    expect(res).toEqual({ authenticated: true });
    expect(fetchMock).toHaveBeenCalledWith("https://api.example.com/api/auth/status", {
      headers: { "Content-Type": "application/json" },
    });
  });

  it("resolveApiBaseUrl derives host port 8000 in browser when non-local and default", async () => {
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000";
    vi.stubGlobal("window", { location: { protocol: "https:", hostname: "192.168.1.50" } });
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({ total_following: 1 }),
    });
    await relationshipApi.getAnalytics();
    expect(fetchMock).toHaveBeenCalledWith("https://192.168.1.50:8000/api/relationships/analytics", {
      headers: { "Content-Type": "application/json" },
    });
  });

  it("resolveApiBaseUrl keeps localhost when browser hostname is localhost or 127.0.0.1", async () => {
    vi.stubGlobal("window", { location: { protocol: "https:", hostname: "localhost" } });
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({}) });
    await relationshipApi.getHealth();
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8000/api/health", {
      headers: { "Content-Type": "application/json" },
    });

    vi.stubGlobal("window", { location: { protocol: "http:", hostname: "127.0.0.1" } });
    await relationshipApi.getHealth();
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8000/api/health", {
      headers: { "Content-Type": "application/json" },
    });

    vi.stubGlobal("window", { location: { protocol: "http:", hostname: "" } });
    await relationshipApi.getHealth();
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8000/api/health", {
      headers: { "Content-Type": "application/json" },
    });
  });

  it("throws ApiError with parsed detail and flags on HTTP error", async () => {
    fetchMock.mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({
        detail: "2FA obrigatorio",
        requires_2fa: true,
        requires_challenge: false,
      }),
    });
    await expect(
      relationshipApi.login({ username: "u", password: "p" })
    ).rejects.toMatchObject({
      name: "Error",
      message: "2FA obrigatorio",
      requires2fa: true,
      requiresChallenge: false,
    });
    expect(fetchMock).toHaveBeenCalledWith("http://localhost:8000/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username: "u", password: "p" }),
      headers: { "Content-Type": "application/json" },
    });
  });

  it("throws ApiError with HTTP fallback message when error JSON fails or lacks detail", async () => {
    fetchMock.mockResolvedValueOnce({
      ok: false,
      status: 502,
      json: async () => {
        throw new Error("bad json");
      },
    });
    await expect(relationshipApi.logout()).rejects.toThrowError(new ApiError("Erro HTTP 502"));
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8000/api/auth/logout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });

    fetchMock.mockResolvedValueOnce({
      ok: false,
      status: 403,
      json: async () => ({ requires_challenge: true }),
    });
    await expect(relationshipApi.sync()).rejects.toMatchObject({
      message: "Erro HTTP 403",
      requires2fa: false,
      requiresChallenge: true,
    });

    fetchMock.mockResolvedValueOnce({
      ok: false,
      status: 500,
      json: async () => null,
    });
    await expect(relationshipApi.sync()).rejects.toMatchObject({
      message: "Erro HTTP 500",
      requires2fa: false,
      requiresChallenge: false,
    });
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8000/api/relationships/sync", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });
  });

  it("builds list query params properly and ignores ALL or blank search", async () => {
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({ items: [] }) });

    await relationshipApi.list({ listType: "not_following_back", bucket: "ALL", search: "   " });
    expect(fetchMock).toHaveBeenLastCalledWith(
      "http://localhost:8000/api/relationships?list_type=not_following_back",
      { headers: { "Content-Type": "application/json" } }
    );

    await relationshipApi.list({ listType: "followers", bucket: "A", search: " victor " });
    expect(fetchMock).toHaveBeenLastCalledWith(
      "http://localhost:8000/api/relationships?list_type=followers&bucket=A&q=victor",
      { headers: { "Content-Type": "application/json" } }
    );
  });

  it("encodes pk on unfollow and removeFollower", async () => {
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({ ok: true }) });

    await relationshipApi.unfollow("123/456");
    expect(fetchMock).toHaveBeenLastCalledWith(
      "http://localhost:8000/api/relationships/123%2F456/unfollow",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      }
    );

    await relationshipApi.removeFollower("789/abc");
    expect(fetchMock).toHaveBeenLastCalledWith(
      "http://localhost:8000/api/relationships/789%2Fabc/remove-follower",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      }
    );
  });
});
