"""Headless Chrome coverage for a key-free Capstone launch and the header agent."""
from datetime import date
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

TABS = ("Overview", "Valuation", "Portfolio", "Add an Investment", "Projections", "Ask the AI", "Committee", "Methods")
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "screenshots" / "ui-v5"


def main():
    OUTPUT.mkdir(exist_ok=True, parents=True)
    records = []
    expect.set_options(timeout=30000)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1050})
        page.set_default_timeout(30000)
        js_errors = []
        page.on("pageerror", lambda error: js_errors.append(str(error)))
        page.goto(os.getenv("CAPSTONE_TEST_URL", "http://127.0.0.1:8503"))
        expect(page.get_by_role("heading", name="Your portfolio in one minute")).to_be_visible()
        for view in ("Client view", "Analyst view"):
            choice = page.get_by_role("radio", name=view, exact=True)
            if not choice.is_checked():
                page.get_by_text(view, exact=True).click()
            expect(choice).to_be_checked()
            for tab in TABS:
                selected = page.get_by_role("tab", name=tab, exact=True)
                selected.click()
                expect(selected).to_have_attribute("aria-selected", "true")
                panel = page.get_by_role("tabpanel")
                expect(panel.get_by_text("The question", exact=True)).to_be_visible()
                assert panel.locator(".studio-guide-question").evaluate("""row => {
                    const text = row.querySelector('p');
                    const label = row.querySelector('.studio-guide-label');
                    return row.clientWidth > 500 && label.clientWidth === 140 &&
                        text.scrollWidth <= text.clientWidth + 1 &&
                        text.clientHeight <= parseFloat(getComputedStyle(text).lineHeight) + 1;
                }"""), f"Collapsed guide layout on {tab}"
                if view == "Analyst view" and tab in ("Valuation", "Portfolio", "Projections"):
                    details = panel.locator("details[open]").filter(has_text="Show the detailed numbers")
                    expect(details.first).to_be_visible()
                title = f"{view.split()[0].lower()}-{tab.lower().replace(' ', '-')}"
                page.screenshot(path=OUTPUT / (title + ".png"))
                expect(page.get_by_test_id("stException")).to_have_count(0)
                expect(page.get_by_test_id("stError")).to_have_count(0)
                records.append({"view": view, "tab": tab, "status": "rendered"})
                if view == "Client view":
                    page.get_by_role("button", name="Ask AI", exact=True).click()
                    dialog = page.get_by_role("dialog")
                    expect(dialog).to_be_visible()
                    expect(dialog.get_by_text("Add GENAI_API_KEY to .env to use the AI agent")).to_be_visible()
                    page.keyboard.press("Escape")
                    expect(dialog).to_have_count(0)
                    records[-1]["header_agent"] = "opened"
                print(view, tab, flush=True)
        for width in (1280, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 1050})
            ask = page.get_by_role("button", name="Ask AI", exact=True)
            expect(ask).to_be_visible()
            bounds = ask.bounding_box()
            assert bounds and width / 2 < bounds["x"] < width and bounds["x"] + bounds["width"] <= width
            records.append({"viewport": width, "header_agent": "visible", "x": round(bounds["x"])})
        page.get_by_text("Compare scenarios", exact=True).click()
        expect(page.get_by_role("region", name="scenario comparison").first).to_be_visible()
        page.screenshot(path=OUTPUT / "scenario-comparison.png")
        page.get_by_text("Compare scenarios", exact=True).click()
        page.set_viewport_size({"width": 1440, "height": 1050})
        page.get_by_role("tab", name="Overview", exact=True).click()
        page.get_by_text("Client view", exact=True).click()
        page.get_by_text("Display", exact=True).click()
        page.get_by_text("Light", exact=True).click()
        expect(page.get_by_role("radio", name="Light", exact=True)).to_be_checked()
        page.screenshot(path=OUTPUT / "client-overview-light.png")
        for width in (1280, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 1050})
            expect(page.get_by_role("button", name="Ask AI", exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            records.append({"theme": "Light", "viewport": width, "header_agent": "visible"})
        assert not js_errors, js_errors
        browser.close()
    (OUTPUT / "browser-checks.json").write_text(json.dumps({
        "date": date.today().isoformat(), "browser": "Chrome (headless)", "provider_mode": "key-free",
        "source_commit": os.getenv("CAPSTONE_TEST_COMMIT", ""), "checks": records,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
