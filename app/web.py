"""Flask web dashboard for browsing live CMDB data."""

from __future__ import annotations

import os

from flask import Flask, flash, redirect, render_template, url_for

from .collection import run_live_collection
from .queries import (
    fetch_dashboard_summary,
    fetch_high_utilization_volumes,
    fetch_host_details,
    fetch_hosts,
)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("CMDB_WEB_SECRET", "it635-cmdb-demo")

    @app.get("/")
    def dashboard() -> str:
        return render_template(
            "dashboard.html",
            summary=fetch_dashboard_summary(),
            hosts=fetch_hosts(),
            hot_volumes=fetch_high_utilization_volumes(),
        )

    @app.post("/collect")
    def collect() -> str:
        try:
            result = run_live_collection()
            flash(
                f"Live collection completed successfully. Ingested {result.host_count} host records.",
                "success",
            )
        except Exception as exc:  # noqa: BLE001 - surfacing collection issues to the UI is intentional.
            flash(str(exc), "error")

        return redirect(url_for("dashboard"))

    @app.get("/hosts")
    def hosts_view() -> str:
        return render_template("hosts.html", hosts=fetch_hosts())

    @app.get("/hosts/<hostname>")
    def host_detail(hostname: str) -> str:
        details = fetch_host_details(hostname)
        if details is None:
            flash(f"Host '{hostname}' was not found in the CMDB.", "error")
            return redirect(url_for("hosts_view"))

        return render_template(
            "host_detail.html",
            host=details["host"],
            users=details["users"],
            storage=details["storage"],
        )

    return app


app = create_app()
