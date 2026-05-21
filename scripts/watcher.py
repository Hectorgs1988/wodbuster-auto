from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    context = browser.new_context(
        storage_state="storage/session.json"
    )

    page = context.new_page()

    page.goto("https://tizona.wodbuster.com/user/default.aspx")

    input("Pulsa ENTER para cerrar...")

    browser.close()