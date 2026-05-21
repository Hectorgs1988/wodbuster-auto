from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    context = browser.new_context()

    page = context.new_page()

    page.goto("https://tizona.wodbuster.com/user/default.aspx")

    input("Haz login manual y pulsa ENTER aquí cuando termines...")

    context.storage_state(path="storage/session.json")

    print("Sesión guardada correctamente")

    browser.close()