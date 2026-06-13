import streamlit as st
import pandas as pd
from streamlit_folium import folium_static
import folium
from folium.plugins import MarkerCluster
from datetime import datetime

df = pd.read_csv("mapdata.csv", encoding="cp949")
df = df.fillna("X")

df.columns = df.columns.str.strip()

df["lat"] = df["위도"].astype(float)
df["lon"] = df["경도"].astype(float)

st.subheader("주소 검색")
name = st.text_input("주소", placeholder="주소지 입력")

only_open = st.checkbox("운영중인 시설만 보기")


def check_open(row):
    now = datetime.now()
    current_time = datetime.strptime(now.strftime("%H:%M"), "%H:%M")
    weekday = now.weekday()

    try:
        if weekday < 5:
            start = datetime.strptime(row["평일운영시작시각"], "%H:%M")
            end = datetime.strptime(row["평일운영종료시각"], "%H:%M")
        else:
            start = datetime.strptime(row["주말운영시작시각"], "%H:%M")
            end = datetime.strptime(row["주말운영종료시각"], "%H:%M")

        return start <= current_time <= end
    except:
        return False


if name:
    filtered_df = df[
        df["소재지도로명주소"].str.contains(name, na=False)
    ]
else:
    filtered_df = df

if only_open:
    filtered_df = filtered_df[
        filtered_df.apply(check_open, axis=1)
    ]

st.subheader("시설 리스트")

event = st.dataframe(
    filtered_df[
        ["개방시설명", "소재지도로명주소", "휴관일"]
    ],
    on_select="rerun",
    selection_mode="single-row",
    hide_index=True,
    use_container_width=True,
)

selected_rows = event["selection"]["rows"]

st.subheader("지도")

if selected_rows:
    selected_row = filtered_df.iloc[selected_rows[0]]

    map_df = pd.DataFrame([selected_row])

    center = [
        selected_row["lat"],
        selected_row["lon"]
    ]

    m = folium.Map(
        location=center,
        zoom_start=18
    )

elif not filtered_df.empty:
    map_df = filtered_df

    center = [
        filtered_df.iloc[0]["lat"],
        filtered_df.iloc[0]["lon"]
    ]

    zoom = 16 if name else 12

    m = folium.Map(
        location=center,
        zoom_start=zoom
    )

    if len(filtered_df) > 1 and not name:
        bounds = [
            [filtered_df["lat"].min(), filtered_df["lon"].min()],
            [filtered_df["lat"].max(), filtered_df["lon"].max()]
        ]

        m.fit_bounds(bounds)

else:
    map_df = filtered_df

    m = folium.Map(
        location=[37.5665, 126.9780],
        zoom_start=12
    )

marker_cluster = MarkerCluster().add_to(m)

for idx, row in map_df.iterrows():

    now = datetime.now()
    current_time = datetime.strptime(now.strftime("%H:%M"), "%H:%M")
    weekday = now.weekday()

    try:
        if weekday < 5:
            start = datetime.strptime(row["평일운영시작시각"], "%H:%M")
            end = datetime.strptime(row["평일운영종료시각"], "%H:%M")
        else:
            start = datetime.strptime(row["주말운영시작시각"], "%H:%M")
            end = datetime.strptime(row["주말운영종료시각"], "%H:%M")

        if start <= current_time <= end:
            status = "🟢 운영중"
        else:
            status = "🔴 마감"

    except:
        status = "정보없음"

    url = str(row["홈페이지주소"]).strip()

    if url == "X" or url.lower() == "nan" or url == "":
        homepage_html = "X"

    else:
        if not url.startswith("http"):
            url = "https://" + url

        homepage_html = f"""
        <a href="{url}" target="_blank" style="
            display:inline-block;
            padding:5px 10px;
            background:#e7edf7;
            color:black;
            text-decoration:none;
            border-radius:5px;
        ">
            바로가기
        </a>
        """

    htmlstr = f"""
    <table style="
        border-collapse: collapse;
        width: 100%;
        font-size:13px;
        text-align:center;
    ">

    <tr style="background-color:#5062A0; color:white;">
        <th colspan="2">운영 정보</th>
    </tr>

    <tr><td>현재 상태</td><td><b>{status}</b></td></tr>

    <tr><td>휴관일</td><td>{row["휴관일"]}</td></tr>
    <tr><td>사용료</td><td>{row["사용료"]}</td></tr>

    <tr style="background-color:#f2f2f2;">
        <td colspan="2"><b>평일 운영시간</b></td>
    </tr>

    <tr><td>시작</td><td>{row["평일운영시작시각"]}</td></tr>
    <tr><td>종료</td><td>{row["평일운영종료시각"]}</td></tr>

    <tr style="background-color:#f2f2f2;">
        <td colspan="2"><b>주말 운영시간</b></td>
    </tr>

    <tr><td>시작</td><td>{row["주말운영시작시각"]}</td></tr>
    <tr><td>종료</td><td>{row["주말운영종료시각"]}</td></tr>

    <tr style="background-color:#d1e5fc;">
        <td colspan="2"><b>시설 예약</b></td>
    </tr>

    <tr><td>신청 방법</td><td>{row["신청방법구분"]}</td></tr>
    <tr><td>전화번호</td><td>{row["사용안내전화번호"]}</td></tr>

    <tr>
        <td>홈페이지</td>
        <td>{homepage_html}</td>
    </tr>

    </table>
    """

    iframe = folium.IFrame(
        html=htmlstr,
        width=450,
        height=350
    )

    popup = folium.Popup(
        iframe,
        max_width=450
    )

    folium.Marker(
        location=[row["lat"], row["lon"]],
        tooltip=row["소재지도로명주소"],
        popup=popup,
    ).add_to(marker_cluster)

folium_static(m)