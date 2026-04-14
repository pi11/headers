from sanic import Sanic
from sanic.response import text, html as html_response
from jinja2 import Environment, FileSystemLoader, select_autoescape
from dotenv import load_dotenv
import os

load_dotenv()

app = Sanic("headers")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

jinja_env = Environment(
    loader=FileSystemLoader(os.path.join(BASE_DIR, "templates")),
    autoescape=select_autoescape(["html"]),
)


def get_client_ip(request) -> str:
    # Cloudflare puts real client IP here
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        return cf_ip.strip()

    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    return request.ip or "unknown"


def get_ua(request) -> str:
    return request.headers.get("User-Agent") or "unknown"


@app.get("/")
async def index(request):
    ip = get_client_ip(request)
    ua = get_ua(request)
    template = jinja_env.get_template("index.html")
    return html_response(template.render(ip=ip, ua=ua))


@app.get("/ip")
async def ip_endpoint(request):
    return text(get_client_ip(request))


@app.get("/ua")
async def ua_endpoint(request):
    return text(get_ua(request))


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        workers=int(os.getenv("WORKERS", 1)),
        debug=os.getenv("DEBUG", "false").lower() == "true",
        auto_reload=os.getenv("DEBUG", "false").lower() == "true",
    )
