import asyncio
import os

from playwright.async_api import async_playwright
from reportlab.pdfgen import canvas


async def main():
    html_path = "file:///" + os.path.abspath("Arsenal-The-Tour-Pitch.html").replace("\\", "/")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})

        print(f"Loading {html_path}...")
        await page.goto(html_path, wait_until="networkidle")

        # Allow initial animations and canvas particles to settle.
        await page.wait_for_timeout(3000)

        num_slides = 12
        screenshots = []

        for i in range(num_slides):
            print(f"Capturing slide {i + 1}/{num_slides}...")
            await page.click(f'.slide-dot[data-slide="{i}"]')

            # Wait for smooth scrolling and reveal animations.
            await page.wait_for_timeout(2000)
            await page.wait_for_timeout(1000)

            shot_path = f"scratch_slide_{i}.png"
            await page.screenshot(path=shot_path)
            screenshots.append(shot_path)

        await browser.close()

        print("Stitching screenshots into PDF...")
        pdf_path = "Arsenal-The-Tour-Pitch.pdf"
        c = canvas.Canvas(pdf_path, pagesize=(1920, 1080))

        for img_path in screenshots:
            c.drawImage(img_path, 0, 0, 1920, 1080)
            c.showPage()
        c.save()

        print(f"Successfully created {pdf_path}")

        for s in screenshots:
            try:
                os.remove(s)
            except OSError:
                pass


if __name__ == "__main__":
    asyncio.run(main())
