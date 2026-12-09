"""Run with Playwright and Chrome against the locally running Capstone app."""
import os
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

OUTPUT = Path(__file__).resolve().parents[1] / "screenshots" / "ui-v5"


def main():
    expect.set_options(timeout=30000)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1050})
        page.set_default_timeout(30000)
        page.goto(os.environ.get("CAPSTONE_TEST_URL", "http://127.0.0.1:8503"))
        page.wait_for_function("window.capstoneNumberNotes === true")
        page.get_by_text("Analyst view", exact=True).click()
        expect(page.get_by_role("radio", name="Analyst view")).to_be_checked()
        popover = page.locator("#number-provenance")
        for name, count in (("Overview", 4), ("Valuation", 9), ("Portfolio", 3), ("Add an Investment", 1), ("Projections", 2)):
            page.get_by_role("tab", name=name, exact=True).click()
            buttons = page.locator(".number-note:visible")
            for index in range(count):
                button = buttons.nth(index)
                assert not page.get_by_test_id("stException").count()
                page.mouse.move(0, 0)
                expect(button).to_be_visible()
                button.hover()
                expect(popover).to_contain_text("=")
                content = popover.text_content()
                assert "=" in content and re.search(r"\d", content), content
            path = OUTPUT / f"popover-{name.lower().replace(' ', '-')}.png"
            page.screenshot(path=path)
            print(f"{name}: {count} hover samples", flush=True)
        button = page.locator(".number-note:visible").first
        page.mouse.move(0, 0)
        button.focus()
        popover.wait_for()
        page.keyboard.press("Escape")
        popover.wait_for(state="hidden")
        button.click()
        popover.wait_for()
        assert not page.get_by_test_id("stException").count()
        coords = popover.bounding_box()
        assert coords and coords["x"] >= 0 and coords["y"] >= 0
        viewport = page.viewport_size
        assert coords["x"] + coords["width"] <= viewport["width"]
        assert coords["y"] + coords["height"] <= viewport["height"]
        touch = browser.new_page(viewport={"width": 850, "height": 900}, has_touch=True, is_mobile=True)
        touch.goto(os.environ.get("CAPSTONE_TEST_URL", "http://127.0.0.1:8503"))
        touch.wait_for_function("window.capstoneNumberNotes === true")
        touch.locator(".number-note:visible").first.tap()
        expect(touch.locator("#number-provenance")).to_be_visible()
        print("Touch tap and viewport bounds passed")
        print("Focus, Escape and click passed")


if __name__ == "__main__":
    main()
