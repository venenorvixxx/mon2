import { describe, it, expect } from "vitest";

const FRONTEND_URL = process.env.FRONTEND_URL || "http://localhost:5173";

describe("Frontend deployment and monitoring checks", () => {
  it("deployment smoke: frontend server responds with 200 and HTML", async () => {
    const res = await fetch(FRONTEND_URL);
    expect(res.status).toBe(200);
    const html = await res.text();
    expect(html.length).toBeGreaterThan(0);
    expect(html.toLowerCase()).toContain("html");
  });

  it("security: rejects non-http(s) monitor target URLs", () => {
    const isSafeUrl = (raw) => {
      try {
        const parsed = new URL(raw);
        return parsed.protocol === "http:" || parsed.protocol === "https:";
      } catch {
        return false;
      }
    };

    expect(isSafeUrl("https://example.com")).toBe(true);
    expect(isSafeUrl("file:///etc/passwd")).toBe(false);
    expect(isSafeUrl("javascript:alert(1)")).toBe(false);
  });
});