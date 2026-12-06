import json

from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.builders.statetimeline import Panel as StateTimeline
from grafana_foundation_sdk.models.dashboard import ValueMap, ValueMappingResult



from grafana_foundation_sdk.cog.encoder import JSONEncoder

def build_inference_health_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder =( Dashboard("Instance Health overview")
        .uid("prometheus-inference-health-overview")
        .tags(["prometheus", "health"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))


    builder = builder.with_panel(
        StateTimeline()
        .title("Engine Sleep State")
        .datasource(ds)
        .height(8)
        .span(8)
        .with_target(
            PromQuery()
            .expr("sum by (instance) (vllm:engine_sleep_state{sleep_state='weights_offloaded'}) + 2 * sum by (instance) (vllm:engine_sleep_state{sleep_state='discard_all'})")
            .legend_format("{{instance}}")
            .ref_id("A")
        )
        .mappings([
            ValueMap(
                options={
                    "0": ValueMappingResult(text="Awake", color="green", index=0),
                    "1": ValueMappingResult(text="Weights offloaded", color="yellow", index=1),
                    "2": ValueMappingResult(text="Discarded all", color="red", index=2),
                }
            ),
        ])
    )

    builder = builder.with_panel(
        StateTimeline()
        .title("Prometheus Up Status")
        .datasource(ds)
        .height(8)
        .span(8)
        .with_target(
            PromQuery()
            .expr('up{job="vllm"}')
            .legend_format("{{instance}}")
            .ref_id("A")
        )
        .mappings([
            ValueMap(
                options={
                    "0": ValueMappingResult(text="Down", color="red", index=0),
                    "1": ValueMappingResult(text="Up", color="green", index=1),
                }
            ),
        ])
    )


    builder = builder.with_panel(
        Timeseries()
        .title("Count of successfully processed requests")
        .datasource(ds)
        .height(8)
        .span(12)
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("sum by (finished_reason) (rate(vllm:request_success_total[5m]))")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Total admissions rejected for any reason")
        .datasource(ds)
        .height(8)
        .span(12)
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("sum by (reason) (rate(vllm:admission_rejections_total[5m]))")
        )
    )

    
    #TODO: Put it in scheduling category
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