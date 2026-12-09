"""Check the Ask AI surface and the unobstructed comparison label in Chrome."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

OUTPUT = Path(__file__).resolve().parents[1] / "screenshots/ui-v5"
BASE = os.getenv("CAPSTONE_TEST_URL", "http://127.0.0.1:8506")


def main():
    expect.set_options(timeout=30000)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 1000})
        page.goto(BASE)
        ask = page.get_by_role("button", name="Ask AI", exact=True)
        for name, color in (("dark", "rgb(23, 23, 21)"), ("light", "rgb(251, 248, 239)")):
            if name == "light":
                page.get_by_text("Display", exact=True).click()
                page.get_by_text("Light", exact=True).click()
                expect(page.get_by_role("radio", name="Light", exact=True)).to_be_checked()
            ask.click()
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            expect(dialog).to_have_css("background-color", color)
            expect(dialog.locator("..")).not_to_have_attribute("data-entering", "true")
            bounds = dialog.bounding_box()
            assert bounds and 0 <= bounds["x"] and bounds["x"] + bounds["width"] <= 1281
            assert dialog.evaluate("(node) => node.scrollWidth <= node.clientWidth + 1")
            page.screenshot(path=OUTPUT / f"agent-panel-{name}-1280.png")
            page.keyboard.press("Escape")
            expect(dialog).to_have_count(0)
        page.get_by_role("tab", name="Valuation", exact=True).click()
        plot = page.locator(".st-key-visa-cases")
        label = page.locator(".studio-chart-price")
        for width in (1280, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            expect(plot).to_be_visible()
            expect(label.get_by_role("button", name="$402.61", exact=True)).to_be_visible()
            label.scroll_into_view_if_needed()
            label_box, plot_box = label.bounding_box(), plot.bounding_box()
            assert label_box["y"] + label_box["height"] <= plot_box["y"] + 1
            page.screenshot(path=OUTPUT / f"comparison-price-{width}.png")
        expect(page.get_by_test_id("stException")).to_have_count(0)
    print("Panel themes at 1280 px and non-overlapping comparison price at 1280/1440 px passed.")


if __name__ == "__main__":
    main()
