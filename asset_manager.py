"""
Alpha FMC IT Asset & Onboarding Manager
========================================
A CLI tool demonstrating IT support operations automation for a financial
services consulting environment.

Features:
  - Employee onboarding IT checklist generation
  - IT asset inventory tracking (laptops, mobiles, peripherals)
  - Employee offboarding workflow
  - Support ticket SLA tracker

Usage:
  python asset_manager.py onboarding --name "Jane Smith" --role "Consultant" --start-date "2026-04-01"
  python asset_manager.py inventory add --type laptop --model "Dell Latitude 5540" --serial "ABC12345" --assignee "Jane Smith"
  python asset_manager.py inventory list
  python asset_manager.py offboarding --name "John Doe" --last-day "2026-03-31"
  python asset_manager.py tickets list --status open
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

# ---------------------------------------------------------------------------
# Data store (lightweight JSON files in ./data/)
# ---------------------------------------------------------------------------

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ASSETS_FILE  = os.path.join(DATA_DIR, "assets.json")
TICKETS_FILE = os.path.join(DATA_DIR, "tickets.json")


def ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def load_json(path: str, default=None):
    if default is None:
        default = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path: str, data) -> None:
    ensure_data_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ---------------------------------------------------------------------------
# SLA thresholds (hours)
# ---------------------------------------------------------------------------
SLA_THRESHOLDS = {
    "P1": 4,    # Critical — system down
    "P2": 8,    # High — significant impact
    "P3": 24,   # Medium — standard request
    "P4": 72,   # Low — minor issue
}


# ---------------------------------------------------------------------------
# Onboarding
# ---------------------------------------------------------------------------

ONBOARDING_CHECKLIST = [
    ("Hardware",        "Assign and prepare Windows 10/11 laptop from inventory"),
    ("Hardware",        "Configure docking station and peripherals (monitor, keyboard, mouse)"),
    ("Hardware",        "Test audio/video conferencing setup (Zoom/Teams)"),
    ("Identity",        "Create Azure Active Directory account"),
    ("Identity",        "Assign appropriate AD groups and security groups"),
    ("Microsoft 365",   "Assign Office 365 licence (E3/E5 as per role)"),
    ("Microsoft 365",   "Configure Outlook profile and shared mailboxes"),
    ("Collaboration",   "Add to Slack workspace and relevant channels"),
    ("Collaboration",   "Provision Zoom account and test connectivity"),
    ("Collaboration",   "Set up Jira/Asana access for project tracking"),
    ("Collaboration",   "Grant Box cloud storage access"),
    ("Network/VPN",     "Install and configure VPN client (Zscaler)"),
    ("Network/VPN",     "Test VPN connectivity and confirm Palo Alto policy applied"),
    ("Security",        "Enrol device in Microsoft Intune MDM"),
    ("Security",        "Enable BitLocker encryption on laptop"),
    ("Security",        "Configure MFA on all accounts"),
    ("Support",         "Register asset in IT inventory system"),
    ("Support",         "Create welcome ticket in Halo ITSM and resolve on completion"),
    ("Handover",        "Walk new joiner through IT systems and self-service portal"),
    ("Handover",        "Share IT acceptable use policy and security guidelines"),
]


@click.group()
def cli():
    """Alpha FMC IT Asset & Onboarding Manager — IT Support Operations CLI."""
    pass


@cli.command()
@click.option("--name", required=True, help="Employee full name")
@click.option("--role", default="Consultant", help="Job role/title")
@click.option("--start-date", default=str(date.today()), help="Start date (YYYY-MM-DD)")
@click.option("--department", default="Consulting", help="Department")
def onboarding(name: str, role: str, start_date: str, department: str) -> None:
    """Generate an IT onboarding checklist for a new employee."""
    console.print(Panel(
        f"[bold cyan]IT Onboarding Checklist[/bold cyan]\n"
        f"Employee: [bold]{name}[/bold] | Role: {role} | Dept: {department} | Start: {start_date}",
        expand=False
    ))

    table = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold blue")
    table.add_column("Category", style="cyan", width=18)
    table.add_column("Task", width=60)
    table.add_column("Status", style="yellow", width=10)

    for category, task in ONBOARDING_CHECKLIST:
        table.add_row(category, task, "[ ] Pending")

    console.print(table)

    # Save report
    report = {
        "type": "onboarding",
        "employee": name,
        "role": role,
        "department": department,
        "start_date": start_date,
        "generated_at": datetime.now().isoformat(),
        "tasks": [{"category": c, "task": t, "status": "pending"} for c, t in ONBOARDING_CHECKLIST],
    }
    ensure_data_dir()
    report_path = os.path.join(DATA_DIR, f"onboarding_{name.replace(' ', '_')}_{start_date}.json")
    save_json(report_path, report)
    console.print(f"\n[green]Checklist saved:[/green] {report_path}")
    console.print(f"[bold green]Total tasks: {len(ONBOARDING_CHECKLIST)}[/bold green]")


# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------

@cli.group()
def inventory():
    """Manage IT asset inventory."""
    pass


@inventory.command("add")
@click.option("--type",     "asset_type", required=True,
              type=click.Choice(["laptop","mobile","monitor","peripheral","docking-station","printer","other"]))
@click.option("--model",    required=True, help="Device model")
@click.option("--serial",   required=True, help="Serial number")
@click.option("--assignee", default="Unassigned", help="Assigned to employee")
@click.option("--purchase-date", default=str(date.today()), help="Purchase date (YYYY-MM-DD)")
@click.option("--warranty-years", default=3, help="Warranty length in years")
def inventory_add(asset_type: str, model: str, serial: str, assignee: str,
                  purchase_date: str, warranty_years: int) -> None:
    """Add a new asset to the inventory."""
    assets = load_json(ASSETS_FILE)

    # Check duplicate serial
    if any(a["serial"] == serial for a in assets):
        console.print(f"[red]ERROR: Serial {serial} already exists in inventory.[/red]")
        sys.exit(1)

    try:
        pd = datetime.strptime(purchase_date, "%Y-%m-%d").date()
        warranty_expiry = str(pd.replace(year=pd.year + warranty_years))
    except ValueError:
        warranty_expiry = "Unknown"

    asset = {
        "id": len(assets) + 1,
        "type": asset_type,
        "model": model,
        "serial": serial,
        "assignee": assignee,
        "purchase_date": purchase_date,
        "warranty_expiry": warranty_expiry,
        "status": "assigned" if assignee != "Unassigned" else "available",
        "added_at": datetime.now().isoformat(),
    }
    assets.append(asset)
    save_json(ASSETS_FILE, assets)

    console.print(f"[green]Asset added:[/green] {asset_type} | {model} | Serial: {serial} | Assigned: {assignee}")
    console.print(f"  Warranty expires: {warranty_expiry}")


@inventory.command("list")
@click.option("--type", "asset_type", default=None, help="Filter by asset type")
@click.option("--assignee", default=None, help="Filter by assignee")
def inventory_list(asset_type: Optional[str], assignee: Optional[str]) -> None:
    """List all assets in inventory."""
    assets = load_json(ASSETS_FILE)

    if asset_type:
        assets = [a for a in assets if a["type"] == asset_type]
    if assignee:
        assets = [a for a in assets if assignee.lower() in a["assignee"].lower()]

    if not assets:
        console.print("[yellow]No assets found matching criteria.[/yellow]")
        return

    table = Table(title="IT Asset Inventory", box=box.ROUNDED, show_header=True,
                  header_style="bold blue")
    table.add_column("ID",       style="dim",    width=4)
    table.add_column("Type",     style="cyan",   width=15)
    table.add_column("Model",                    width=22)
    table.add_column("Serial",   style="yellow", width=12)
    table.add_column("Assignee",                 width=18)
    table.add_column("Status",                   width=11)
    table.add_column("Warranty", style="dim",    width=12)

    today = date.today()
    for a in assets:
        try:
            exp = datetime.strptime(a["warranty_expiry"], "%Y-%m-%d").date()
            expiring_soon = (exp - today).days < 90
            warranty_str = f"[red]{a['warranty_expiry']}[/red]" if expiring_soon else a["warranty_expiry"]
        except Exception:
            warranty_str = a.get("warranty_expiry", "Unknown")

        status_color = "green" if a["status"] == "available" else "blue"
        table.add_row(
            str(a["id"]),
            a["type"],
            a["model"],
            a["serial"],
            a["assignee"],
            f"[{status_color}]{a['status']}[/{status_color}]",
            warranty_str,
        )

    console.print(table)
    console.print(f"\nTotal: [bold]{len(assets)}[/bold] assets")


@inventory.command("summary")
def inventory_summary() -> None:
    """Show asset inventory summary."""
    assets = load_json(ASSETS_FILE)
    if not assets:
        console.print("[yellow]No assets in inventory.[/yellow]")
        return

    from collections import Counter
    type_counts    = Counter(a["type"]   for a in assets)
    status_counts  = Counter(a["status"] for a in assets)

    console.print(Panel("[bold cyan]Asset Inventory Summary[/bold cyan]", expand=False))

    t1 = Table(box=box.SIMPLE, show_header=True, header_style="bold blue")
    t1.add_column("Asset Type"); t1.add_column("Count", justify="right")
    for k, v in sorted(type_counts.items()):
        t1.add_row(k, str(v))
    console.print(t1)

    t2 = Table(box=box.SIMPLE, show_header=True, header_style="bold blue")
    t2.add_column("Status"); t2.add_column("Count", justify="right")
    for k, v in sorted(status_counts.items()):
        color = "green" if k == "available" else "blue"
        t2.add_row(f"[{color}]{k}[/{color}]", str(v))
    console.print(t2)

    console.print(f"Total assets: [bold]{len(assets)}[/bold]")


# ---------------------------------------------------------------------------
# Offboarding
# ---------------------------------------------------------------------------

OFFBOARDING_CHECKLIST = [
    ("Access",        "Disable Azure Active Directory account"),
    ("Access",        "Revoke all Office 365 licences"),
    ("Access",        "Remove from all AD groups and security groups"),
    ("Access",        "Deactivate Slack account and transfer ownership of channels"),
    ("Access",        "Deactivate Zoom account"),
    ("Access",        "Remove Jira/Asana access"),
    ("Access",        "Revoke Box access and transfer file ownership"),
    ("Access",        "Disable VPN credentials (Zscaler profile)"),
    ("Access",        "Revoke MFA tokens and authentication apps"),
    ("Device",        "Recover laptop, docking station, and all peripherals"),
    ("Device",        "Wipe and re-image laptop (factory reset)"),
    ("Device",        "Return device to available stock in inventory"),
    ("Device",        "Recover mobile device and remove from MDM (Intune)"),
    ("Security",      "Audit and rotate any shared credentials the employee had access to"),
    ("Security",      "Review email for any outstanding shared project deliverables"),
    ("Documentation", "Update IT asset register — mark devices as available"),
    ("Documentation", "Close all open Halo ITSM tickets associated with the leaver"),
    ("Documentation", "File offboarding report and store in IT records"),
]


@cli.command()
@click.option("--name",     required=True, help="Employee full name")
@click.option("--last-day", default=str(date.today()), help="Last working day (YYYY-MM-DD)")
@click.option("--department", default="Consulting", help="Department")
def offboarding(name: str, last_day: str, department: str) -> None:
    """Generate an IT offboarding checklist for a departing employee."""
    console.print(Panel(
        f"[bold red]IT Offboarding Checklist[/bold red]\n"
        f"Employee: [bold]{name}[/bold] | Dept: {department} | Last day: {last_day}",
        expand=False
    ))

    table = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold red")
    table.add_column("Category", style="cyan", width=18)
    table.add_column("Task",                   width=60)
    table.add_column("Status",  style="yellow", width=10)

    for category, task in OFFBOARDING_CHECKLIST:
        table.add_row(category, task, "[ ] Pending")

    console.print(table)

    report = {
        "type": "offboarding",
        "employee": name,
        "department": department,
        "last_day": last_day,
        "generated_at": datetime.now().isoformat(),
        "tasks": [{"category": c, "task": t, "status": "pending"} for c, t in OFFBOARDING_CHECKLIST],
    }
    ensure_data_dir()
    report_path = os.path.join(DATA_DIR, f"offboarding_{name.replace(' ', '_')}_{last_day}.json")
    save_json(report_path, report)
    console.print(f"\n[green]Offboarding checklist saved:[/green] {report_path}")
    console.print(f"[bold green]Total tasks: {len(OFFBOARDING_CHECKLIST)}[/bold green]")


# ---------------------------------------------------------------------------
# Tickets
# ---------------------------------------------------------------------------

@cli.group()
def tickets():
    """Manage support tickets with SLA tracking."""
    pass


@tickets.command("log")
@click.option("--title",    required=True, help="Brief description")
@click.option("--priority", default="P3",
              type=click.Choice(["P1","P2","P3","P4"]), help="Priority")
@click.option("--reporter", default="Anonymous", help="Reported by")
@click.option("--category", default="General",
              type=click.Choice(["Hardware","Software","Access","Network","AV","Onboarding","Other","General"]))
def tickets_log(title: str, priority: str, reporter: str, category: str) -> None:
    """Log a new support ticket."""
    all_tickets = load_json(TICKETS_FILE)
    sla_hours = SLA_THRESHOLDS[priority]
    due = datetime.now() + timedelta(hours=sla_hours)

    ticket = {
        "id": f"TKT-{len(all_tickets)+1:04d}",
        "title": title,
        "priority": priority,
        "category": category,
        "reporter": reporter,
        "status": "open",
        "sla_hours": sla_hours,
        "created_at": datetime.now().isoformat(),
        "due_by": due.isoformat(),
        "resolved_at": None,
    }
    all_tickets.append(ticket)
    save_json(TICKETS_FILE, all_tickets)

    console.print(f"[green]Ticket logged:[/green] [{ticket['id']}] {title}")
    console.print(f"  Priority: [bold]{priority}[/bold] | SLA: {sla_hours}h | Due by: {due.strftime('%Y-%m-%d %H:%M')}")


@tickets.command("resolve")
@click.argument("ticket_id")
def tickets_resolve(ticket_id: str) -> None:
    """Mark a ticket as resolved."""
    all_tickets = load_json(TICKETS_FILE)
    for t in all_tickets:
        if t["id"].upper() == ticket_id.upper():
            t["status"] = "resolved"
            t["resolved_at"] = datetime.now().isoformat()
            save_json(TICKETS_FILE, all_tickets)
            console.print(f"[green]Resolved:[/green] {t['id']} — {t['title']}")
            return
    console.print(f"[red]Ticket {ticket_id} not found.[/red]")


@tickets.command("list")
@click.option("--status", default=None, type=click.Choice(["open","resolved","all"]))
@click.option("--priority", default=None, type=click.Choice(["P1","P2","P3","P4"]))
def tickets_list(status: Optional[str], priority: Optional[str]) -> None:
    """List support tickets."""
    all_tickets = load_json(TICKETS_FILE)

    filtered = all_tickets
    if status and status != "all":
        filtered = [t for t in filtered if t["status"] == status]
    if priority:
        filtered = [t for t in filtered if t["priority"] == priority]

    if not filtered:
        console.print("[yellow]No tickets found.[/yellow]")
        return

    now = datetime.now()
    table = Table(title="Support Tickets", box=box.ROUNDED, show_header=True,
                  header_style="bold blue")
    table.add_column("ID",        style="dim",  width=10)
    table.add_column("Priority",               width=8)
    table.add_column("Category",  style="cyan", width=12)
    table.add_column("Title",                  width=35)
    table.add_column("Reporter",               width=14)
    table.add_column("Status",                 width=10)
    table.add_column("SLA",                    width=12)

    for t in filtered:
        pri_color = {"P1": "red", "P2": "orange3", "P3": "yellow", "P4": "dim"}.get(t["priority"], "white")
        status_color = "green" if t["status"] == "resolved" else "blue"

        if t["status"] == "open":
            due = datetime.fromisoformat(t["due_by"])
            sla_remaining = due - now
            hours_left = sla_remaining.total_seconds() / 3600
            if hours_left < 0:
                sla_str = f"[red]BREACHED[/red]"
            elif hours_left < 2:
                sla_str = f"[orange3]{hours_left:.1f}h left[/orange3]"
            else:
                sla_str = f"[green]{hours_left:.1f}h left[/green]"
        else:
            sla_str = "[dim]Resolved[/dim]"

        table.add_row(
            t["id"],
            f"[{pri_color}]{t['priority']}[/{pri_color}]",
            t["category"],
            t["title"][:34],
            t.get("reporter", ""),
            f"[{status_color}]{t['status']}[/{status_color}]",
            sla_str,
        )

    console.print(table)

    open_count     = sum(1 for t in filtered if t["status"] == "open")
    resolved_count = sum(1 for t in filtered if t["status"] == "resolved")
    console.print(f"\nShowing [bold]{len(filtered)}[/bold] tickets | "
                  f"Open: [blue]{open_count}[/blue] | Resolved: [green]{resolved_count}[/green]")


@tickets.command("sla-report")
def tickets_sla_report() -> None:
    """Generate an SLA compliance report."""
    all_tickets = load_json(TICKETS_FILE)
    if not all_tickets:
        console.print("[yellow]No tickets to report on.[/yellow]")
        return

    now = datetime.now()
    total   = len(all_tickets)
    met     = 0
    breached = 0

    for t in all_tickets:
        if t["status"] == "resolved" and t["resolved_at"]:
            resolved = datetime.fromisoformat(t["resolved_at"])
            due      = datetime.fromisoformat(t["due_by"])
            if resolved <= due:
                met += 1
            else:
                breached += 1
        elif t["status"] == "open":
            due = datetime.fromisoformat(t["due_by"])
            if now > due:
                breached += 1

    compliance = round(met / total * 100, 1) if total > 0 else 0.0
    console.print(Panel(
        f"[bold cyan]SLA Compliance Report[/bold cyan]\n"
        f"Total tickets: {total} | Met SLA: [green]{met}[/green] | "
        f"Breached: [red]{breached}[/red] | Compliance: [bold]{compliance}%[/bold]",
        expand=False
    ))


# ---------------------------------------------------------------------------
# Demo data loader
# ---------------------------------------------------------------------------

@cli.command("demo")
def demo() -> None:
    """Load demonstration data to showcase all features."""
    console.print("[bold cyan]Loading Alpha FMC IT Support demo data...[/bold cyan]\n")

    # Demo: onboarding
    from click.testing import CliRunner
    runner = CliRunner()

    runner.invoke(onboarding, ["--name", "Sarah Johnson", "--role", "Senior Consultant",
                                "--start-date", "2026-04-01", "--department", "Asset Management"])

    runner.invoke(inventory.commands["add"], [
        "--type", "laptop", "--model", "Dell Latitude 5540", "--serial", "DL-2026-001",
        "--assignee", "Sarah Johnson", "--purchase-date", "2026-01-15", "--warranty-years", "3",
    ])
    runner.invoke(inventory.commands["add"], [
        "--type", "docking-station", "--model", "Dell WD22TB4", "--serial", "DS-2026-001",
        "--assignee", "Sarah Johnson", "--purchase-date", "2026-01-15", "--warranty-years", "3",
    ])
    runner.invoke(inventory.commands["add"], [
        "--type", "mobile", "--model", "iPhone 15 Pro", "--serial", "IP-2026-001",
        "--assignee", "Sarah Johnson", "--purchase-date", "2026-02-01", "--warranty-years", "2",
    ])
    runner.invoke(inventory.commands["add"], [
        "--type", "laptop", "--model", "Dell Latitude 5540", "--serial", "DL-2026-002",
        "--assignee", "Unassigned", "--purchase-date", "2025-11-10", "--warranty-years", "3",
    ])

    runner.invoke(tickets.commands["log"], [
        "--title", "Outlook not syncing on Sarah Johnson laptop",
        "--priority", "P2", "--reporter", "Sarah Johnson", "--category", "Software",
    ])
    runner.invoke(tickets.commands["log"], [
        "--title", "Docking station second monitor not detected",
        "--priority", "P3", "--reporter", "Sarah Johnson", "--category", "Hardware",
    ])
    runner.invoke(tickets.commands["log"], [
        "--title", "VPN drops intermittently when connecting from home",
        "--priority", "P2", "--reporter", "James Liu", "--category", "Network",
    ])

    console.print("\n[bold green]Demo data loaded. Try these commands:[/bold green]")
    console.print("  python asset_manager.py inventory list")
    console.print("  python asset_manager.py inventory summary")
    console.print("  python asset_manager.py tickets list --status open")
    console.print("  python asset_manager.py tickets sla-report")
    console.print("  python asset_manager.py offboarding --name 'Sarah Johnson' --last-day '2026-12-31'")


if __name__ == "__main__":
    cli()
