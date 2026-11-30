import pytest
from playwright.sync_api import expect


def test_agent_sees_both_accounts(page, portal_url):
    page.goto(portal_url)
    expect(page.get_by_role("table", name="Tickets (6)")).to_be_visible()
    expect(page.get_by_role("cell", name="Northwind", exact=True)).to_have_count(3)
    expect(page.get_by_role("cell", name="Contoso", exact=True)).to_have_count(3)


def test_customer_only_sees_northwind(page, portal_url):
    page.goto(portal_url)
    page.get_by_role("link", name="Customer queue").click()
    expect(page.get_by_role("table", name="Tickets (3)")).to_be_visible()
    expect(page.get_by_role("cell", name="Northwind", exact=True)).to_have_count(3)
    expect(page.get_by_text("Contoso", exact=True)).to_have_count(0)


@pytest.mark.parametrize(
    ("state", "expected_ids"),
    [
        ("Breached", ["SUP-101", "SUP-104"]),
        ("At risk", ["SUP-102", "SUP-105"]),
        ("On track", ["SUP-103", "SUP-106"]),
    ],
    ids=["breached", "at-risk", "on-track"],
)
def test_agent_filters_by_sla(page, portal_url, state, expected_ids):
    page.goto(portal_url)
    page.get_by_label("SLA state").select_option(state)
    page.get_by_role("button", name="Apply filter").click()
    table = page.get_by_role("table", name="Tickets (2)")
    expect(table.get_by_role("rowheader")).to_have_text(expected_ids)
    expect(table.get_by_role("cell", name=state, exact=True)).to_have_count(2)


def test_customer_filter_preserves_account_scope(page, portal_url):
    page.goto(f"{portal_url}/customer?sla=Breached")
    table = page.get_by_role("table", name="Tickets (1)")
    expect(table.get_by_role("rowheader")).to_have_text(["SUP-101"])


def test_keyboard_access_to_filter(page, portal_url):
    page.goto(portal_url)
    for control in (
        page.get_by_role("link", name="Agent queue"),
        page.get_by_role("link", name="Customer queue"),
        page.get_by_role("combobox", name="SLA state"),
        page.get_by_role("button", name="Apply filter"),
    ):
        page.keyboard.press("Tab")
        expect(control).to_be_focused()

    page.keyboard.press("Shift+Tab")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(page.get_by_role("table", name="Tickets (2)")).to_be_visible()


def test_table_accessible_names(page, portal_url):
    page.goto(portal_url)
    expect(page.get_by_role("main").get_by_role("heading", level=1)).to_have_text(
        "Support queue"
    )
    table = page.get_by_role("table", name="Tickets (6)")
    expect(table.get_by_role("columnheader")).to_have_text(
        ["Ticket", "Subject", "Account", "SLA"]
    )
