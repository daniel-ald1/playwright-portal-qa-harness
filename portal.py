"""Loopback support portal with fixed ticket and role fixtures."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

TICKETS = (
    ("SUP-101", "Northwind", "Invoice export stalled", "Breached"),
    ("SUP-102", "Northwind", "Add billing seat", "At risk"),
    ("SUP-103", "Northwind", "Invoice format question", "On track"),
    ("SUP-104", "Contoso", "Warehouse sync delayed", "Breached"),
    ("SUP-105", "Contoso", "Update billing contact", "At risk"),
    ("SUP-106", "Contoso", "Export delivery summary", "On track"),
)
STATES = ("Breached", "At risk", "On track")
ROLES = {"agent": "Support agent", "customer": "Northwind customer"}


def queue(role, state):
    rows = [
        (ticket_id, company, title, sla)
        for ticket_id, company, title, sla in TICKETS
        if (role == "agent" or company == "Northwind") and (not state or sla == state)
    ]
    options = "".join(
        f'<option{" selected" if label == state else ""}>{label}</option>'
        for label in STATES
    )
    body = "".join(
        f'<tr><th scope="row">{ticket_id}</th><td>{title}</td>'
        f'<td>{company}</td><td><span class="sla">{sla}</span></td></tr>'
        for ticket_id, company, title, sla in rows
    )
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Support queue</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #edf2f7; color: #13243a; font: 16px system-ui; }}
header {{ background: #182d48; color: white; padding: 20px max(24px, calc((100% - 960px)/2)); }}
header a {{ color: white; }}
nav {{ display: flex; gap: 20px; flex-wrap: wrap; }}
main {{ max-width: 960px; margin: 32px auto; padding: 24px; background: white; border-radius: 12px; }}
h1 {{ margin: 0 0 8px; }}
form {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin: 26px 0; }}
select, button {{ font: inherit; padding: 8px 12px; border: 1px solid #56667b; border-radius: 6px; }}
button {{ background: #17477e; color: white; cursor: pointer; }}
:focus-visible {{ outline: 3px solid #da7300; outline-offset: 3px; }}
.table-wrap {{ overflow-x: auto; }}
table {{ width: 100%; border-collapse: collapse; }}
caption {{ text-align: left; font-weight: 600; margin-bottom: 12px; }}
th, td {{ text-align: left; padding: 14px; border-bottom: 1px solid #ccd6e0; }}
thead {{ background: #e5edf7; }}
.sla {{ white-space: nowrap; }}
</style>
<header><nav aria-label="Demo roles">
  <a href="/agent">Agent queue</a><a href="/customer">Customer queue</a>
</nav></header>
<main>
  <h1>Support queue</h1>
  <p>Demo role: {ROLES[role]}</p>
  <form action="/{role}">
    <label for="sla">SLA state</label>
    <select id="sla" name="sla"><option value="">All states</option>{options}</select>
    <button>Apply filter</button>
  </form>
  <div class="table-wrap"><table>
    <caption>Tickets ({len(rows)})</caption>
    <thead><tr><th scope="col">Ticket</th><th scope="col">Subject</th>
      <th scope="col">Account</th><th scope="col">SLA</th></tr></thead>
    <tbody>{body}</tbody>
  </table></div>
</main>
</html>"""


class PortalHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        role = url.path.removeprefix("/") or "agent"
        if role not in ROLES:
            self.send_error(404)
            return

        state = parse_qs(url.query).get("sla", [""])[0]
        if state and state not in STATES:
            self.send_error(400, "Unknown SLA state")
            return

        content = queue(role, state).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), PortalHandler) as server:
        print("Support portal at http://127.0.0.1:8000", flush=True)
        server.serve_forever()
