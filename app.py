import gradio as gr
import plotly.express as px
import pandas as pd

df = pd.read_csv("construction_dataset.csv")

LABOR_RATE = 360
df["daily_labor_cost"] = df["Labor_Required"] * LABOR_RATE
df["delay_cost"] = (df["Task_Duration_Days"] * 0.1 * df["daily_labor_cost"]).round(0)
df["risk_score"] = (
    (df["Risk_Level"] == "High").astype(int) * 3 +
    (df["Resource_Constraint_Score"] + df["Site_Constraint_Score"]) +
    (df["Dependency_Count"] / df["Dependency_Count"].max()) +
    (df["Task_Duration_Days"] / df["Task_Duration_Days"].max())
).round(3)

top10 = df.nlargest(10, "risk_score")[
    ["Task_ID", "Task_Duration_Days", "Labor_Required", "Equipment_Units",
     "Material_Cost_USD", "Risk_Level", "Resource_Constraint_Score",
     "Site_Constraint_Score", "Dependency_Count", "delay_cost", "risk_score"]
].reset_index(drop=True)
top10.index += 1
top10.columns = ["Task ID", "Duration (Days)", "Workers", "Equipment Units",
                 "Material Cost ($)", "Risk Level", "Resource Constraint",
                 "Site Constraint", "Dependencies", "Delay Cost (10%)", "Risk Score"]

def chart1():
    data = df.groupby("Risk_Level")["Task_Duration_Days"].mean().reset_index()
    fig = px.bar(data, x="Risk_Level", y="Task_Duration_Days",
                 title="Average Task Duration by Risk Level",
                 labels={"Task_Duration_Days": "Avg Duration (Days)", "Risk_Level": "Risk Level"},
                 color="Risk_Level",
                 color_discrete_map={"High":"#C84B31","Medium":"#C99700","Low":"#2ECC71"})
    fig.update_layout(paper_bgcolor="#0C2340", plot_bgcolor="#112240",
                      font_color="#FFFFFF", title_font_color="#C99700")
    return fig

def chart2():
    data = df.groupby("Dependency_Count")["delay_cost"].mean().reset_index()
    fig = px.bar(data, x="Dependency_Count", y="delay_cost",
                 title="Dependencies vs. Average Delay Cost",
                 labels={"delay_cost": "Avg Delay Cost ($)", "Dependency_Count": "Number of Dependencies"},
                 color_discrete_sequence=["#C99700"])
    fig.update_layout(paper_bgcolor="#0C2340", plot_bgcolor="#112240",
                      font_color="#FFFFFF", title_font_color="#C99700")
    return fig

def chart3():
    fig = px.histogram(df, x="Resource_Constraint_Score",
                       title="Resource Constraint Score Distribution",
                       labels={"Resource_Constraint_Score": "Resource Constraint Score"},
                       nbins=10, color_discrete_sequence=["#C99700"])
    fig.update_layout(paper_bgcolor="#0C2340", plot_bgcolor="#112240",
                      font_color="#FFFFFF", title_font_color="#C99700")
    return fig

def watchlist_chart():
    fig = px.bar(top10, x="Task ID", y="Delay Cost (10%)",
                 title="Top 10 Riskiest Tasks — Financial Exposure if Delayed 10%",
                 labels={"Delay Cost (10%)": "Delay Cost ($)", "Task ID": "Task"},
                 color="Risk Level",
                 color_discrete_map={"High":"#C84B31","Medium":"#C99700","Low":"#2ECC71"},
                 text="Delay Cost (10%)")
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside")
    fig.update_layout(paper_bgcolor="#0C2340", plot_bgcolor="#112240",
                      font_color="#FFFFFF", title_font_color="#C99700")
    return fig

nd_theme = gr.themes.Base(
    primary_hue=gr.themes.colors.yellow,
    neutral_hue=gr.themes.colors.slate,
    font=gr.themes.GoogleFont("Georgia"),
).set(
    body_background_fill="#0C2340",
    body_text_color="#FFFFFF",
    block_background_fill="#112240",
    block_border_color="#1E3A5F",
    block_title_text_color="#C99700",
    button_primary_background_fill="#C99700",
    button_primary_text_color="#0C2340",
    input_background_fill="#071828",
    input_border_color="#1E3A5F",
    input_text_color="#FFFFFF",
)

with gr.Blocks(theme=nd_theme, title="ConstructIQ") as app:
    gr.Markdown("# 🏗️ ConstructIQ — Construction Risk & Cost Advisor")
    gr.Markdown("Helping construction managers decide which tasks to prioritize, how to order them, and how to allocate resources.")

    with gr.Tabs():

        with gr.Tab("📊 Charts"):
            gr.Markdown("### Chart 1 — Average Task Duration by Risk Level")
            gr.Markdown("High-risk tasks are more unpredictable — even average-length ones can cascade delays across the project.")
            gr.Plot(chart1())
            gr.Markdown("### Chart 2 — Dependencies vs. Average Delay Cost")
            gr.Markdown("Tasks with more dependencies cost significantly more when delayed because they block downstream work.")
            gr.Plot(chart2())
            gr.Markdown("### Chart 3 — Resource Constraint Score Distribution")
            gr.Markdown("Tasks with scores above 0.8 are your biggest scheduling bottlenecks — any disruption here is expensive.")
            gr.Plot(chart3())

        with gr.Tab("🚨 Risk Watchlist"):
            gr.Markdown("### Top 10 Most Critical Tasks")
            gr.Markdown("These tasks scored highest on our risk model — combining risk level, dependencies, constraint scores, and duration.")
            total_exposure = top10["Delay Cost (10%)"].sum()
            gr.Markdown(f"⚠️ **Total financial exposure across these 10 tasks: ${total_exposure:,.0f}** if each slips by just 10%.")
            gr.Plot(watchlist_chart())
            gr.Markdown("### Full Watchlist Table")
            gr.Dataframe(top10, wrap=True)

app.launch()