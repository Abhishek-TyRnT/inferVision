import json

from grafana_foundation_sdk.builders.dashboard import Dashboard, Row
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.cog.encoder import JSONEncoder


def build_inference_throughput_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder =( Dashboard("Inference throughput overview")
        .uid("prometheus-inference-throughput-overview")
        .tags(["prometheus", "throughput"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))

    builder = builder.with_panel(
        Timeseries()
        .title("Average output token throughput")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("tokens/s")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("rate(vllm:request_generation_tokens_sum[5m])")
        )
    )

    builder = builder.with_panel(
        Timeseries()
        .title("Average request throughput")
        .datasource(ds)
        .height(8)
        .span(12)
        .unit("tokens/s")
        .with_target(
            PromQuery()
            .ref_id("A")
            .expr("sum by (finished_reason) (rate(vllm:request_success_total[5m]))")
        )
    )


    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))   
