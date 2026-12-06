import json

from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.builders.dashboard import Dashboard, Row, ThresholdsConfig
from grafana_foundation_sdk.builders.prometheus import Dataquery as PromQuery
from grafana_foundation_sdk.models.dashboard import DataSourceRef
from grafana_foundation_sdk.models.common import TimeZoneBrowser
from grafana_foundation_sdk.models.dashboard import Threshold, ThresholdsMode
from grafana_foundation_sdk.builders.gauge import Panel as Gauge



def build_inference_resource_utilization_dashboard(datasource_uid: str) -> dict:
    ds = DataSourceRef(type_val="prometheus", uid=datasource_uid)

    builder =( Dashboard("Inference resource utilization overview")
        .uid("inference-utilization-overview")
        .tags(["prometheus", "utilization"])
        .refresh("15s")
        .time("now-1h", "now")
        .timezone(TimeZoneBrowser)
        .with_row(Row("Overview")))

    thresholds = (
        ThresholdsConfig()
        .mode(ThresholdsMode.ABSOLUTE)
        .steps([
            Threshold(value=None, color="green"),
            Threshold(value=70, color="orange"),
            Threshold(value=90, color="red"),
        ])
    )


    builder = builder.with_panel(
            Gauge()
            .title("KV Cache utilization")
            .unit("percent")
            .min(0).max(100)
            .thresholds(thresholds)
            .with_target(
                PromQuery()
                .ref_id("A")
                .expr("rate(vllm:kv_cache_usage_perc[5m]) * 100")
            )
    )

    return json.loads(JSONEncoder(sort_keys=True).encode(builder.build()))   


    