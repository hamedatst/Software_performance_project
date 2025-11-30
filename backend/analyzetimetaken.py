#!/usr/bin/env python3
import pandas as pd

def main():
    # 1) Load the CSV
    try:
        df = pd.read_csv("search_results.csv")
        print(df.head())
    except FileNotFoundError:
        print("ERROR: search_results.csv not found in this directory.")
        return

    # 2) Keep only successful requests and convert times
    df = df[df["status_code"] == 200].copy()
    df["response_time_ms"] = pd.to_numeric(df["response_time_ms"], errors="coerce")

    # 3) Compute overall metrics
    overall = {
        "total_requests": len(df),
        "avg_ms":       df["response_time_ms"].mean(),
        "median_ms":    df["response_time_ms"].median(),
        "p90_ms":       df["response_time_ms"].quantile(0.90),
        "p95_ms":       df["response_time_ms"].quantile(0.95),
    }

    print("\n=== OVERALL PERFORMANCE METRICS ===")
    for name, value in overall.items():
        print(f"{name:20s}: {value:.2f} ms" if "ms" in name else f"{name:20s}: {value}")

    # 4) Per-query stats and top-10 slowest
    stats = (
        df.groupby("query")["response_time_ms"]
          .agg(count="count", mean="mean", median="median", p90=lambda x: x.quantile(0.90))
          .reset_index()
    )
    top10 = stats.sort_values("mean", ascending=False).head(10)

    print("\n=== TOP 10 SLOWEST QUERIES ===")
    print(top10.to_string(index=False, 
                          formatters={
                              "count": "{:d}".format,
                              "mean": "{:.2f}".format,
                              "median": "{:.2f}".format,
                              "p90": "{:.2f}".format
                          }))

    # 5) (Optional) write these summaries out
    overall_df = pd.DataFrame([overall])
    overall_df.to_csv("summary_overall.csv", index=False)
    top10.to_csv("summary_top10.csv", index=False)
    print("\nWrote summary_overall.csv and summary_top10.csv")

    
    df['response_time_ms'] = pd.to_numeric(df['response_time_ms'], errors='coerce')
    save_top_slow_queries_plot(df, "top1000_slow_queries.png")



import matplotlib.pyplot as plt

def save_top_slow_queries_plot(df, output_path="top100_slow_queries.png"):


    df_sorted = df.sort_values('response_time_ms', ascending=False).head(1000)

    plt.figure(figsize=(12, 6))
    plt.scatter(df_sorted['query'], df_sorted['response_time_ms'], s=10)
    plt.xticks(rotation=90, fontsize=4)
    plt.xlabel('Query')
    plt.ylabel('Response Time (ms)')
    plt.title('Top 100 Slowest Queries')
    plt.tight_layout()

    # save to file
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"Plot saved to {output_path}")


# Example usage:
# import pandas as pd
# df = pd.read_csv("search_results.csv")
# df['response_time_ms'] = pd.to_numeric(df['response_time_ms'], errors='coerce')
# plot_top_slow_queries(df)



if __name__ == "__main__":
    main()
