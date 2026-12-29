"""Exercita o HTML publicado no Chromium com Leaflet local e sem baixar mapas."""

from pathlib import Path
import shutil
import sys

from playwright.sync_api import expect, sync_playwright


def local_assets(route):
    prefix = "https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet."
    for extension in ("js", "css"):
        if route.request.url == prefix + extension:
            return route.fulfill(path=Path("build") / f"leaflet-test.{extension}")
    return route.abort()


def check(path):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("google-chrome"))
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(8000)
        page.route("**/*", local_assets)
        page.set_content(path.read_text(encoding="utf-8"), wait_until="load")
        page.get_by_text("Sem fundo", exact=True).click()
        expect(page.locator(".leaflet-tile")).to_have_count(0)
        expect(page.locator("#sample")).to_contain_text("30 de 30")
        # Encontra a célula pelo centro geográfico mesmo se o zoom mudar.
        position = page.evaluate("""() => {
          const map = window[document.querySelector(".folium-map").id];
          const cell = Object.values(map._layers).find(layer => layer instanceof L.Polygon);
          return map.latLngToContainerPoint(cell.getBounds().getCenter());
        }""")
        page.mouse.click(position["x"], position["y"])
        expect(page.locator("#reading")).to_contain_text("µg/m³")
        page.select_option("#metric", label="RLINE · evolução horária")
        expect(page.locator("#period")).to_contain_text("H01")
        page.locator("#play").click()
        page.wait_for_function("document.getElementById('hour').value !== '0'")
        page.locator("#play").click()
        expect(page.locator("#period")).not_to_contain_text("H01")
        expect(page.locator("#wind")).to_contain_text("m/s")
        page.get_by_text("Satélite", exact=True).click()
        expect(page.locator('img[src*="World_Imagery"]').first).to_be_attached()
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    check(Path(sys.argv[1]))
