# python -m streamlit run realmap.py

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

import plotly.express as px

df.columns = df.columns.str.strip()

df["lat"] = df["위도"].astype(float)
df["lon"] = df["경도"].astype(float)



st.subheader(" 서울시 자치구별 공공시설 분석")

def get_district(address):

    address = str(address)

    seoul_districts = [
        "강남구", "강동구", "강북구", "강서구",
        "관악구", "광진구", "구로구", "금천구",
        "노원구", "도봉구", "동대문구", "동작구",
        "마포구", "서대문구", "서초구", "성동구",
        "성북구", "송파구", "양천구", "영등포구",
        "용산구", "은평구", "종로구", "중구", "중랑구"
    ]

    for district in seoul_districts:
        if district in address:
            return district

    return None


df["자치구"] = df["소재지도로명주소"].apply(get_district)


seoul_df = df[df["자치구"].notna()].copy()

district_count = (
    seoul_df["자치구"]
    .value_counts()
    .reset_index()
)

district_count.columns = ["자치구", "시설 개수"]

district_count = district_count.sort_values(
    "시설 개수",
    ascending=False
)

st.write(" ① 서울시 자치구별 공공시설 개수")

st.dataframe(
    district_count,
    hide_index=True,
    use_container_width=True
)


district_bar = px.bar(
    district_count,
    x="자치구",
    y="시설 개수",
    title="서울시 자치구별 공공시설 개수",
    text="시설 개수"
)

district_bar.update_traces(
    textposition="outside"
)

st.plotly_chart(
    district_bar,
    use_container_width=True
)

st.write(" ② 자치구별 공공시설 유형 다양성")

district_type_data = []

for district in seoul_df["자치구"].unique():

    temp = seoul_df[
        seoul_df["자치구"] == district
    ]

    types = (
        temp["개방시설유형구분"]
        .astype(str)
        .str.split("+")
        .explode()
        .str.strip()
    )

    types = types[
        (types != "X") &
        (types != "") &
        (types != "nan")
    ]

    district_type_data.append({
        "자치구": district,
        "시설 유형 수": types.nunique()
    })


district_type_count = pd.DataFrame(
    district_type_data
)

district_type_count = district_type_count.sort_values(
    "시설 유형 수",
    ascending=False
)

st.dataframe(
    district_type_count,
    hide_index=True,
    use_container_width=True
)


type_bar = px.bar(
    district_type_count,
    x="자치구",
    y="시설 유형 수",
    title="서울시 자치구별 공공시설 유형 다양성",
    text="시설 유형 수"
)

type_bar.update_traces(
    textposition="outside"
)

st.plotly_chart(
    type_bar,
    use_container_width=True
)

st.write(" ③ 서울시 공공시설 무료·유료 현황")

price_data = (
    seoul_df["유료사용여부"]
    .astype(str)
    .str.upper()
    .replace({
        "Y": "유료",
        "N": "무료"
    })
)

price_count = price_data.value_counts().reset_index()

price_count.columns = [
    "이용료 구분",
    "시설 개수"
]

price_count = price_count[
    price_count["이용료 구분"].isin(["무료", "유료"])
]

st.dataframe(
    price_count,
    hide_index=True,
    use_container_width=True
)


price_fig = px.pie(
    price_count,
    names="이용료 구분",
    values="시설 개수",
    title="서울시 공공시설 무료·유료 비율"
)

price_fig.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

st.plotly_chart(
    price_fig,
    use_container_width=True
)

st.write("### ④ 서울시 자치구별 수용 가능 인원")

seoul_df["수용가능인원수_숫자"] = pd.to_numeric(
    seoul_df["수용가능인원수"],
    errors="coerce"
)

capacity = (
    seoul_df
    .groupby("자치구")["수용가능인원수_숫자"]
    .agg(
        시설개수="count",
        총수용인원="sum",
        평균수용인원="mean"
    )
    .reset_index()
)

capacity["평균수용인원"] = (
    capacity["평균수용인원"]
    .round(1)
)

capacity = capacity.sort_values(
    "총수용인원",
    ascending=False
)

capacity.columns = [
    "자치구",
    "수용인원 데이터가 있는 시설 수",
    "총 수용 가능 인원",
    "시설 1개당 평균 수용인원"
]

st.dataframe(
    capacity,
    hide_index=True,
    use_container_width=True
)

st.write("### 자치구별 총 수용 가능 인원")

total_capacity_fig = px.bar(
    capacity,
    x="자치구",
    y="총 수용 가능 인원",
    title="서울시 자치구별 총 공공시설 수용 가능 인원",
    text="총 수용 가능 인원"
)

total_capacity_fig.update_traces(
    textposition="outside"
)

st.plotly_chart(
    total_capacity_fig,
    use_container_width=True
)

st.write("### 자치구별 시설 1개당 평균 수용인원")

average_capacity_fig = px.bar(
    capacity.sort_values(
        "시설 1개당 평균 수용인원",
        ascending=False
    ),
    x="자치구",
    y="시설 1개당 평균 수용인원",
    title="서울시 자치구별 시설 1개당 평균 수용인원",
    text="시설 1개당 평균 수용인원"
)

average_capacity_fig.update_traces(
    textposition="outside"
)

st.plotly_chart(
    average_capacity_fig,
    use_container_width=True
)

import re

def classify_facility(text):

    text = str(text).strip()

    if text in ["X", "", "nan"]:
        return []

    text = text.replace("배드맨턴장", "배드민턴장")
    text = text.replace("다목적실)", "다목적실")
    text = text.replace("기타(수영장", "기타(수영장)")


    bracket_match = re.search(r"기타\((.*?)\)", text)

    if bracket_match:
        text = bracket_match.group(1).strip()

    bracket_match = re.search(r"\((.*?)\)", text)

    if bracket_match:
        inside = bracket_match.group(1).strip()

        if inside:
            text = inside

    text = re.sub(r"\s*등\s*$", "", text).strip()

    parts = re.split(r"\+|,|및", text)

    result = []

    for part in parts:

        part = part.strip()

        if not part:
            continue

        if part in ["기타", "민원등기타", "휴가"]:
            continue    

        elif part in ["회의실", "대회의실", "소회의실"]:
            category = "회의실"

        elif part in ["강의실", "강의교육실"]:
            category = "강의·교육실"

        elif part in ["강당", "대강당"]:
            category = "강당"

        elif part == "다목적실":
            category = "다목적실"

        elif part == "축구장":
            category = "축구장"

        elif part in ["체육관", "다목적체육관"]:
            category = "체육관"

        elif part == "다목적경기장":
            category = "다목적경기장"

        elif part in ["테니스장", "소프트테니스장"]:
            category = "테니스장"

        elif part in ["풋살경기장"]:
            category = "풋살장"

        elif part == "족구장":
            category = "족구장"

        elif part == "배드민턴장":
            category = "배드민턴장"

        elif part == "배구장":
            category = "배구장"

        elif part == "야구장":
            category = "야구장"

        elif part == "농구장":
            category = "농구장"

        elif part in ["골프장", "그라운드골프장"]:
            category = "골프장"

        elif part == "파크골프장":
            category = "파크골프장"

        elif part == "게이트볼장":
            category = "게이트볼장"

        elif part == "론볼경기장":
            category = "론볼장"

        elif part == "국궁장":
            category = "국궁장"

        elif part == "씨름장":
            category = "씨름장"

        elif part in ["탁구장"]:
            category = "탁구장"

        elif part == "당구장":
            category = "당구장"

        elif part == "헬스장":
            category = "헬스장"

        elif part == "수영장":
            category = "수영장"

        elif part in ["생활체조실", "생활체조장"]:
            category = "생활체조시설"

        elif part == "운동장":
            category = "운동장"

        elif part == "캠핑장":
            category = "캠핑장"

        elif part == "휴양림":
            category = "휴양시설"

        elif part == "전시실":
            category = "전시실"

        elif part == "박물관":
            category = "박물관"

        elif part == "영화관":
            category = "영화관"

        elif part in ["공연장", "소극장"]:
            category = "공연장"

        elif part == "동아리실":
            category = "동아리실"

        elif part == "프로그램실":
            category = "프로그램실"

        elif part == "주민공유공간":
            category = "주민공유공간"

        elif part == "사랑방":
            category = "주민공유공간"

        elif part in ["1세미나실", "2세미나실"]:
            category = "세미나실"

        elif part in ["민방위교육장", "평생학습센터"]:
            category = "교육시설"

        elif part == "구인구직 상담 창구":
            category = "상담시설"

        elif part == "서원":
            category = "문화시설"

        elif part == "광장":
            category = "광장"

        elif part == "도서관":
            category = "도서관"

        elif part == "볼링장":
            category = "볼링장"

        else:
            category = None

        if category is not None and category not in result:
            result.append(category)

    return result

facility_types = (
    df["개방시설유형구분"]
    .apply(classify_facility)
    .explode()
)

facility_types = facility_types[
    (facility_types != "X") &
    (facility_types != "") &
    (facility_types != "nan") &
    (facility_types != "기타") &
    (facility_types.notna())
]


type_count = (
    facility_types
    .value_counts()
    .reset_index()
)

type_count.columns = ["시설 유형", "시설 개수"]

st.write(" 시설 유형별 현황")

st.dataframe(
    type_count,
    hide_index=True,
    use_container_width=True
)

TOP_N = 10

top_types = type_count.head(TOP_N).copy()

other_count = type_count.iloc[TOP_N:]["시설 개수"].sum()

if other_count > 0:

    other = pd.DataFrame({
        "시설 유형": ["기타 시설"],
        "시설 개수": [other_count]
    })

    pie_data = pd.concat(
        [top_types, other],
        ignore_index=True
    )

else:
    pie_data = top_types


fig = px.pie(
    pie_data,
    names="시설 유형",
    values="시설 개수",
    title="전국 공공시설 유형 분포",
    hole=0
)

fig.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

bar_fig = px.bar(
    top_types,
    x="시설 유형",
    y="시설 개수",
    title="주요 공공시설 유형별 개수",
    text="시설 개수"
)

st.plotly_chart(
    bar_fig,
    use_container_width=True
)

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
