import json

from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries

from grafana_foundation_sdk.cog.encoder import JSONEncoder

def build_inference_scheduling_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder =( Dashboard("Engine Scheduling metrics")
        .uid("prometheus-scheduling-overview")
        .tags(["prometheus", "scheduling"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))

    builder = builder.with_panel(
        Timeseries()
        .title("Time spent by requests in waiting phase")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("rate(vllm:request_queue_time_seconds_sum[5m])")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("No of reqs in waiting phase")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("No of requests")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("rate(vllm:request_queue_time_seconds_count[5m])")
        )
    )

    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))