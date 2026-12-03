import json

from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.cog.encoder import JSONEncoder



def build_inference_metric_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    # builder = (
    #     Dashboard("Prometheus Overview")
    #     .uid("prometheus-overview")
    #     .tags(["prometheus", "managed-by-python"])
    #     .refresh("30s")
    #     .time("now-1h", "now")
    #     .timezone(TimeZoneBrowser)
    #     .with_row(Row("Overview"))
    #     .with_panel(
    #         Stat()
    #         .title("Targets up")
    #         .datasource(ds)
    #         .height(6)
    #         .span(6)
    #         .with_target(PromQuery().ref_id("A").expr("sum(up)").legend_format("up"))
    #     )
    #     .with_panel(
    #         Timeseries()
    #         .title("HTTP request rate")
    #         .datasource(ds)
    #         .height(8)
    #         .span(12)
    #         .unit("reqps")
    #         .with_target(
    #             PromQuery()
    #             .ref_id("A")
    #             .expr("sum by (handler) (rate(prometheus_http_requests_total[5m]))")
    #             .legend_format("{{handler}}")
    #         )
    #     )
    # )

    builder =( Dashboard("Inference overview")
        .uid("prometheus-inference-overview")
        .tags(["prometheus", "inference"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))

    builder = builder.with_panel(
        Timeseries()
        .title("Time take for first token, p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:time_to_first_token_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Time take for first token, p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:time_to_first_token_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Time take for output token, p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:request_time_per_output_token_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Time take for output token, p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:request_time_per_output_token_seconds_bucket[5m])) )")
        )
    )
    # The SDK encoder produces Grafana-compatible JSON; load it back into a dict
    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))