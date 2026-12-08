"""FIT VPN — презентационный сайт на Flask.

Запуск:  python app.py   →  http://127.0.0.1:5000
"""
import os
from datetime import date

from flask import Flask, Response, render_template, request, url_for

import config
import content

app = Flask(__name__)
app.config.from_object(config)

# Пункты меню: (endpoint, подпись)
NAV_ITEMS = [
    ("index", "Главная"),
    ("pricing", "Тарифы"),
    ("about", "О сервисе"),
    ("faq", "FAQ"),
    ("contacts", "Контакты"),
]

# SEO-метаданные страниц
META = {
    "index": {
        "title": "FIT VPN — быстрый и понятный VPN за 250 ₽ в месяц",
        "description": "FIT VPN — сервис, который шифрует трафик и защищает "
                       "вас в публичных сетях. Одна цена: 250 ₽ в месяц, "
                       "поддержка в Telegram.",
    },
    "pricing": {
        "title": "Тарифы — FIT VPN",
        "description": "Подписка FIT VPN — 250 ₽ в месяц. Один понятный "
                       "тариф без скрытых платежей. Оформление через "
                       "администратора в Telegram.",
    },
    "about": {
        "title": "О сервисе — FIT VPN",
        "description": "Узнайте, чем живёт FIT VPN: простота, прозрачные "
                       "условия и живая поддержка в Telegram.",
    },
    "faq": {
        "title": "Вопросы и ответы — FIT VPN",
        "description": "Ответы на частые вопросы о FIT VPN: стоимость, "
                       "оформление подписки, устройства и поддержка.",
    },
    "contacts": {
        "title": "Контакты — FIT VPN",
        "description": "Свяжитесь с администратором FIT VPN в Telegram, "
                       "чтобы оформить подписку или задать вопрос.",
    },
    "not_found": {
        "title": "Страница не найдена — FIT VPN",
        "description": "Такой страницы нет. Вернитесь на главную страницу "
                       "FIT VPN.",
    },
}


@app.context_processor
def inject_globals():
    """Переменные, доступные во всех шаблонах."""
    endpoint = request.endpoint or "not_found"
    return {
        "site_name": config.SITE_NAME,
        "price": config.PRICE_RUB,
        "telegram_url": config.TELEGRAM_URL,
        "contact_email": config.CONTACT_EMAIL,
        "nav_items": NAV_ITEMS,
        "current_endpoint": endpoint,
        "meta": META.get(endpoint, META["not_found"]),
        "canonical": request.base_url,
        "year": date.today().year,
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        benefits=content.BENEFITS,
        features=content.FEATURES,
        faq_items=content.FAQ[:5],
    )


@app.route("/pricing")
def pricing():
    return render_template(
        "pricing.html",
        includes=content.PRICE_INCLUDES,
        steps=content.STEPS,
    )


@app.route("/about")
def about():
    return render_template("about.html", values=content.VALUES)


@app.route("/faq")
def faq():
    # Разметка schema.org помогает поисковикам показывать ответы в выдаче.
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
            }
            for item in content.FAQ
        ],
    }
    return render_template(
        "faq.html", faq_items=content.FAQ, faq_schema=faq_schema
    )


@app.route("/contacts")
def contacts():
    return render_template("contacts.html")


@app.route("/robots.txt")
def robots():
    body = "User-agent: *\nAllow: /\nSitemap: {}\n".format(
        url_for("sitemap", _external=True)
    )
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    urls = "".join(
        "<url><loc>{}</loc></url>".format(url_for(endpoint, _external=True))
        for endpoint, _ in NAV_ITEMS
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{urls}</urlset>"
    )
    return Response(xml, mimetype="application/xml")


@app.errorhandler(404)
def page_not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    # Режим отладки включается переменной окружения FLASK_DEBUG=1
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
