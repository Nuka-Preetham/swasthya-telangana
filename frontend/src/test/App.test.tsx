import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import App from "../App";

describe("Swasthya Telangana UI", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation((url: string) => {
        if (url.includes("/hospitals")) {
          return Promise.resolve({ ok: true, json: async () => ({ total: 0, page: 1, page_size: 6, items: [] }) });
        }
        if (url.includes("/stats")) {
          return Promise.resolve({ ok: true, json: async () => ({ real_hospitals: 0 }) });
        }
        return Promise.resolve({ ok: true, json: async () => [] });
      })
    );
  });

  it("renders hero heading, AI search bar, and tagline", () => {
    render(<App />);
    expect(screen.getByText(/Find the Right Hospital\. Access the Right Healthcare Scheme\./i)).toBeInTheDocument();
    expect(screen.getByLabelText("AI Hospital Search")).toBeInTheDocument();
  });

  it("switches languages between English, Telugu, and Hindi", () => {
    render(<App />);
    const langSelect = screen.getByLabelText("Language Selector") as HTMLSelectElement;

    fireEvent.change(langSelect, { target: { value: "te" } });
    expect(screen.getByText(/సరైన ఆసుపత్రిని కనుగొనండి/i)).toBeInTheDocument();

    fireEvent.change(langSelect, { target: { value: "hi" } });
    expect(screen.getByText(/सही अस्पताल खोजें/i)).toBeInTheDocument();

    fireEvent.change(langSelect, { target: { value: "en" } });
  });

  it("toggles dark and light theme", () => {
    render(<App />);
    const btn = screen.getByLabelText("Toggle dark or light theme");
    fireEvent.click(btn);
    expect(document.documentElement.classList.contains("dark")).toBe(true);
    fireEvent.click(btn);
    expect(document.documentElement.classList.contains("dark")).toBe(false);
  });
});
