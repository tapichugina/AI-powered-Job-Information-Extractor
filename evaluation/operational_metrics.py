from statistics import mean
import mlflow


import mlflow
import pandas as pd


def collect_trace_records(run_id: str) -> pd.DataFrame:

    traces = mlflow.search_traces(
        run_id=run_id,
        return_type="list",
        max_results=None
    )

    records = []

    for trace in traces:

        usage = trace.info.token_usage or {}
        cost = getattr(trace.info, "cost", None) or {}

        # Extract reasoning tokens from the LLM span
        reasoning_tokens = None

        for span in trace.data.spans:
            if span.span_type == "CHAT_MODEL":

                outputs = span.outputs or {}
                span_usage = outputs.get("usage") or {}
                details = span_usage.get("output_tokens_details") or {}

                reasoning_tokens = details.get("reasoning_tokens")

                if reasoning_tokens is not None:
                    break

        records.append({
            "trace_id": trace.info.trace_id,
            "input_tokens": usage.get("input_tokens"),
            "reasoning_tokens": reasoning_tokens,
            "output_tokens": usage.get("output_tokens"),
            "total_tokens": usage.get("total_tokens"),
            "cost_usd": cost.get("total_cost"),
            "latency_seconds": (
                trace.info.execution_time_ms / 1000
                if trace.info.execution_time_ms is not None
                else None
            )
        })

    return pd.DataFrame(records)


def aggregate_operational_metrics(records: pd.DataFrame) -> dict:
    
    trace_count = len(records)

    metrics = {
        "trace_count": trace_count
    }

    if trace_count == 0:
        return metrics

    # Coverage metrics
    metrics["token_usage_coverage"] = records["total_tokens"].notna().mean()
    metrics["reasoning_tokens_coverage"] = records["reasoning_tokens"].notna().mean()
    metrics["cost_coverage"] = records["cost_usd"].notna().mean()


    # Token consumption
    for column in ["input_tokens","reasoning_tokens","output_tokens","total_tokens"]:
        values = records[column].dropna()

        if not values.empty:
            metrics[f"total_{column}"] = float(values.sum())
            metrics[f"mean_{column}"] = float(values.mean())


    # Reasoning token ratio
    valid_records = records.dropna(subset=["reasoning_tokens", "output_tokens"])
    total_output_tokens = valid_records["output_tokens"].sum()

    if total_output_tokens > 0:
        metrics["reasoning_token_ratio"] = float(valid_records["reasoning_tokens"].sum()/ total_output_tokens)


    # Cost
    costs = records["cost_usd"].dropna()
    if not costs.empty:
        metrics["total_cost_usd"] = float(costs.sum())
        metrics["mean_cost_usd"] = float(costs.mean())

    # Latency
    latencies = records["latency_seconds"].dropna()

    if not latencies.empty:
        metrics["mean_trace_latency_seconds"] = float(
            latencies.mean()
        )

    return metrics


def evaluate_operational_metrics(run_id: str):

    records = collect_trace_records(run_id)
    metrics = aggregate_operational_metrics(records)

    return metrics, records