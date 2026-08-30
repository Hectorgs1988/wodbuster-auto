from playwright.sync_api import sync_playwright, TimeoutError
from datetime import datetime

URL = "https://tizona.wodbuster.com/user/default.aspx"

TARGET_CLASS = "CROSSFIT"
TARGET_TIME = "18:00"

CHECK_INTERVAL_MS = 2000


def log(message):
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {message}")


def click_target_reservar(page):
    """
    Busca una card que contenga TARGET_CLASS + TARGET_TIME.
    Dentro de esa card, si aparece 'Reservar', hace click.
    Devuelve True si ha hecho click.
    """

    result = page.evaluate(
        """
        ({ targetClass, targetTime }) => {
            const normalize = (text) =>
                (text || "")
                    .replace(/\\s+/g, " ")
                    .trim()
                    .toLowerCase();

            const targetClassNorm = normalize(targetClass);
            const targetTimeNorm = normalize(targetTime);

            const candidates = Array.from(document.querySelectorAll("div, section, article"));

            const cards = candidates
                .filter(el => {
                    const text = normalize(el.innerText);
                    return (
                        text.includes(targetClassNorm) &&
                        text.includes(targetTimeNorm) &&
                        (
                            text.includes("reservar") ||
                            text.includes("avisar") ||
                            text.includes("no avisar")
                        )
                    );
                })
                .map(el => {
                    const rect = el.getBoundingClientRect();
                    return {
                        el,
                        area: rect.width * rect.height,
                        text: normalize(el.innerText)
                    };
                })
                .filter(item => item.area > 10000)
                .sort((a, b) => a.area - b.area);

            if (cards.length === 0) {
                return {
                    clicked: false,
                    reason: "No target card found"
                };
            }

            const card = cards[0].el;
            const cardText = normalize(card.innerText);

            const clickableElements = Array.from(
                card.querySelectorAll("button, a, div, span")
            );

            const reservarElement = clickableElements.find(el =>
                normalize(el.innerText) === "reservar" ||
                normalize(el.innerText).includes("reservar")
            );

            if (!reservarElement) {
                return {
                    clicked: false,
                    reason: "Target card found, but no Reservar button",
                    cardText
                };
            }

            reservarElement.click();

            return {
                clicked: true,
                reason: "Clicked Reservar",
                cardText
            };
        }
        """,
        {
            "targetClass": TARGET_CLASS,
            "targetTime": TARGET_TIME,
        },
    )

    log(f"Estado clase objetivo: {result['reason']}")

    return result["clicked"]


with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)

    context = browser.new_context(
        storage_state="storage/session.json"
    )

    page = context.new_page()
    page.goto(URL)

    page.wait_for_timeout(2000)

    try:
        page.click("text=Reservar clases", timeout=5000)
        log("Página de reservas abierta.")
    except TimeoutError:
        log("No he encontrado 'Reservar clases'. Quizá ya estás en reservas.")

    input(
        f"\nNavega manualmente hasta el día donde esté la clase "
        f"{TARGET_CLASS} {TARGET_TIME} y pulsa ENTER para empezar a vigilar...\n"
    )

    log(f"Watcher iniciado para {TARGET_CLASS} a las {TARGET_TIME}")

    while True:
        try:
            clicked = click_target_reservar(page)

            if clicked:
                log("¡Hueco detectado en la clase objetivo! Intentando confirmar...")

                page.wait_for_timeout(1000)

                for text in ["Aceptar", "Confirmar", "Sí", "Si", "OK"]:
                    btn = page.get_by_text(text, exact=True)
                    if btn.count() > 0:
                        log(f"Confirmación encontrada: {text}")
                        btn.first.click()
                        break

                log("Reserva lanzada. Revisa la web para confirmar.")
                input("Pulsa ENTER para cerrar...")
                break

            page.wait_for_timeout(CHECK_INTERVAL_MS)

        except Exception as e:
            log(f"Error controlado: {e}")
            page.wait_for_timeout(3000)

    browser.close()