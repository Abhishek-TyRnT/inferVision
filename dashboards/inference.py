import json

from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.cog.encoder import JSONEncoder



def build_inference_metric_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder =( Dashboard("Inference Latency overview")
        .uid("prometheus-inference-overview")
        .tags(["prometheus", "latency"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))

    builder = builder.with_panel(
        Timeseries()
        .title("Time taken for first token, p95")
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
        .title("Time taken for first token, p90")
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
        .title("Time taken for output token, p95")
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
        .title("Time taken for output token, p90")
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

    builder = builder.with_panel(
        Timeseries()
        .title("Average inter token latency")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("sum(rate(vllm:inter_token_latency_seconds_sum[5m])) / sum(rate(vllm:inter_token_latency_seconds_count[5m]))")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Inter token latency(ITL) p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:inter_token_latency_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Inter token latency(ITL) p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:inter_token_latency_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Average e2e latency")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("sum(rate(vllm:e2e_request_latency_seconds_sum[5m])) / sum(rate(vllm:e2e_request_latency_seconds_count[5m]))")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title(" e2e latency p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:e2e_request_latency_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("e2e latency p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:e2e_request_latency_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("prefill latency p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:request_prefill_time_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("prefill latency p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:request_prefill_time_seconds_bucket[5m])) )")
        )
    )

    

    builder = builder.with_panel(
        Timeseries()
        .title("prefill latency p95")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.95, sum by (le) ( rate(vllm:request_decode_time_seconds_bucket[5m])) )")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("prefill latency p90")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("seconds")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("histogram_quantile(0.90, sum by (le) ( rate(vllm:request_decode_time_seconds_bucket[5m])) )")
        )
    )
    # The SDK encoder produces Grafana-compatible JSON; load it back into a dict
    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))