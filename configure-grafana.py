#!/usr/bin/env python3
"""Configure Grafana from Python using official/maintained SDKs. Safe to re-run.

- grafana-client           -> datasource, folder, pushing the dashboard
- grafana-foundation-sdk   -> typed builders for the dashboard (no hand-written JSON)

Example:
    python configure_grafana.py --password 'secret' \\
        --prometheus-url http://prometheus:9090
"""

import argparse
import json
import sys
import time

from grafana_client import GrafanaApi
from grafana_client.client import GrafanaClientError
from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.builders.stat import Panel as Stat
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.models.dashboard import DataSourceRef


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Configure Grafana via its API.")
    p.add_argument("--host", default="localhost", help="Grafana host (default: %(default)s)")
    p.add_argument("--port", type=int, default=3000, help="Grafana port (default: %(default)s)")
    p.add_argument("--protocol", choices=["http", "https"], default="http")
    p.add_argument("--user", default="admin", help="Grafana admin user (default: %(default)s)")
    p.add_argument("--password", required=True, help="Grafana admin password")
    p.add_argument(
        "--prometheus-url",
        default="http://prometheus:9090",
        help="Prometheus URL as seen from Grafana (default: %(default)s)",
    )
    p.add_argument("--datasource-uid", default="prometheus", help="UID for the datasource")
    p.add_argument("--folder-uid", default="infra", help="UID for the dashboard folder")
    p.add_argument("--folder-title", default="Infrastructure", help="Title for the folder")
    p.add_argument("--wait", type=int, default=60, help="Seconds to wait for Grafana (default: %(default)s)")
    return p.parse_args()


def is_not_found(err: GrafanaClientError) -> bool:
    return getattr(err, "status_code", None) == 404


def wait_for_grafana(grafana: GrafanaApi, timeout: int) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            grafana.health.check()
            return
        except Exception:
            time.sleep(2)
    sys.exit("Grafana did not become healthy in time")


def ensure_datasource(grafana: GrafanaApi, uid: str, prometheus_url: str) -> None:
    body = {
        "uid": uid,
        "name": "Prometheus",
        "type": "prometheus",
        "access": "proxy",
        "url": prometheus_url,
        "isDefault": True,
    }
    try:
        grafana.datasource.get_datasource_by_uid(uid)
    except GrafanaClientError as err:
        if not is_not_found(err):
            raise
        grafana.datasource.create_datasource(body)
        print("datasource created")
    else:
        grafana.datasource.update_datasource_by_uid(uid, body)
        print("datasource updated")


def ensure_folder(grafana: GrafanaApi, uid: str, title: str) -> None:
    try:
        grafana.folder.get_folder(uid)
    except GrafanaClientError as err:
        if not is_not_found(err):
            raise
        grafana.folder.create_folder(title, uid=uid)
        print("folder created")
    else:
        print("folder exists")


def build_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder = (
        Dashboard("Prometheus Overview")
        .uid("prometheus-overview")
        .tags(["prometheus", "managed-by-python"])
        .refresh("30s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview"))
        .with_panel(
            Stat()
            .title("Targets up")
            .datasource(ds)
            .height(6)
            .span(6)
            .with_target(PromQuery().ref_id("A").expr("sum(up)").legend_format("up"))
        )
        .with_panel(
            Timeseries()
            .title("HTTP request rate")
            .datasource(ds)
            .height(8)
            .span(12)
            .unit("reqps")
            .with_target(
                PromQuery()
                .ref_id("A")
                .expr("sum by (handler) (rate(prometheus_http_requests_total[5m]))")
                .legend_format("{{handler}}")
            )
        )
    )
    # The SDK encoder produces Grafana-compatible JSON; load it back into a dict
    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))


def push_dashboard(grafana: GrafanaApi, folder_uid: str, datasource_uid: str) -> None:
    grafana.dashboard.update_dashboard(
        {
            "dashboard": build_dashboard(datasource_uid),
            "folderUid": folder_uid,
            "overwrite": True,
            "message": "Managed by configure_grafana.py",
        }
    )
    print("dashboard saved")


def main() -> None:
    args = parse_args()
    grafana = GrafanaApi(
        auth=(args.user, args.password),
        host=args.host,
        port=args.port,
        protocol=args.protocol,
        timeout=15,
    )

    wait_for_grafana(grafana, args.wait)
    ensure_datasource(grafana, args.datasource_uid, args.prometheus_url)
    ensure_folder(grafana, args.folder_uid, args.folder_title)
    push_dashboard(grafana, args.folder_uid, args.datasource_uid)
    print(f"Done: {args.protocol}://{args.host}:{args.port}/d/prometheus-overview")


if __name__ == "__main__":
    main()