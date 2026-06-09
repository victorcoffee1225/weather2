import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from pathlib import Path
from streamlit_folium import st_folium

# ======================
# 頁面設定
# ======================

st.set_page_config(
    page_title="台灣氣象測站分析系統",
    layout="wide"
)

# ======================
# 讀取資料
# ======================

weather = pd.read_csv("daily_weather_full.csv")
location = pd.read_csv("station_location.csv")

weather["Date"] = pd.to_datetime(weather["Date"])

# 合併資料
df = weather.merge(
    location,
    on="StationName",
    how="left"
)

# ======================
# 標題
# ======================

st.title("台灣氣象測站分析系統")

st.write("點選地圖圖標或使用左側選單查看測站資料")

# ======================
# 圖示位置
# ======================

ICON_PATH = Path(__file__).parent / "point.png"

# ======================
# 建立地圖
# ======================

m = folium.Map(
    location=[23.8, 121],
    zoom_start=7
)

for _, row in location.iterrows():

    icon = folium.CustomIcon(
        icon_image=str(ICON_PATH),
        icon_size=(35, 35),
        icon_anchor=(17, 35)
    )

    folium.Marker(
        location=[
            row["Latitude"],
            row["Longitude"]
        ],
        popup=row["StationName"],
        tooltip=row["StationName"],
        icon=icon
    ).add_to(m)

# 顯示地圖

map_data = st_folium(
    m,
    width=1200,
    height=500
)

# ======================
# 側邊欄
# ======================

stations = sorted(
    df["StationName"].unique()
)

selected_station = st.sidebar.selectbox(
    "選擇測站",
    stations
)

# ======================
# 地圖點擊優先
# ======================

if map_data:

    popup_station = map_data.get(
        "last_object_clicked_popup"
    )

    if popup_station:
        selected_station = popup_station

# ======================
# 測站資料
# ======================

station_df = df[
    df["StationName"] == selected_station
].copy()

station_df = station_df.sort_values(
    "Date"
)

# ======================
# 標題
# ======================

st.header(f"{selected_station}測站")

# ======================
# 統計資訊
# ======================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "平均溫度",
        f"{station_df['AvgTemperature'].mean():.1f} °C"
    )

with col2:
    st.metric(
        "平均濕度",
        f"{station_df['AvgHumidity'].mean():.1f} %"
    )

with col3:
    st.metric(
        "平均風速",
        f"{station_df['AvgWindSpeed'].mean():.1f} m/s"
    )

with col4:
    st.metric(
        "累積雨量",
        f"{station_df['TotalRainfall'].sum():.1f} mm"
    )

# ======================
# 圖表頁籤
# ======================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "平均溫度",
        "平均濕度",
        "平均風速",
        "平均氣壓",
        "降雨量"
    ]
)

# 平均溫度

with tab1:

    fig = px.line(
        station_df,
        x="Date",
        y="AvgTemperature",
        markers=True,
        title=f"{selected_station} 平均溫度變化"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# 平均濕度

with tab2:

    fig = px.line(
        station_df,
        x="Date",
        y="AvgHumidity",
        markers=True,
        title=f"{selected_station} 平均濕度變化"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# 平均風速

with tab3:

    fig = px.line(
        station_df,
        x="Date",
        y="AvgWindSpeed",
        markers=True,
        title=f"{selected_station} 平均風速變化"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# 平均氣壓

with tab4:

    fig = px.line(
        station_df,
        x="Date",
        y="AvgPressure",
        markers=True,
        title=f"{selected_station} 平均氣壓變化"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# 降雨量

with tab5:

    fig = px.bar(
        station_df,
        x="Date",
        y="TotalRainfall",
        title=f"{selected_station} 降雨量"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ======================
# 原始資料
# ======================

st.subheader("原始資料")

st.dataframe(
    station_df,
    use_container_width=True
)