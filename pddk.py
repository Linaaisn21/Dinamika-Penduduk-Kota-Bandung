import streamlit as st
import pandas as pd
import folium
from streamlit_folium import folium_static
import json
import math
import os

#pengaturan halaman
st.set_page_config(page_title="Dinamika Kota Bandung", layout="wide")

#load data
@st.cache_data
def load_data():
    df = pd.read_csv('penduduk.csv')
    return df

@st.cache_data
def load_geojson():
    file_path = 'bandungeuy.geojson'
    if os.path.exists(file_path):
        with open(file_path,'r', encoding='utf-8') as f:
            return json.load(f)

df = load_data()
bandung_geojson = load_geojson()

#klasifikasi kepadatan dan growth
def get_density_style(val):
    if val <= 18467:
        return '#8B6FD5', 'Sedang'
    elif val <= 35167:
        return '#FF6666', 'Cukup Padat'
    elif val <= 51867:
        return '#7CE071', 'Padat'
    else:
        return '#70BAFF', 'Sangat Padat'

def get_growth_style(val):
    if val < 0:
        return 0.2, '#FF0000', 2 
    elif val <= 1.091:
        return 0.4, 'none', 0
    elif val <= 2.172:
        return 0.6, 'none', 0
    else:
        return 0.8, 'none', 0
    

#bikin sidebar
st.sidebar.header("Konfigurasi Peta")
tahun_pilihan = st.sidebar.select_slider("Pilih Tahun", options=['2020', '2021', '2022', '2023', '2024'], value='2024')
faktor_radius = st.sidebar.slider("Skala Ukuran Lingkaran", 0.01, 1.0, 0.15)

#membuat legenda
st.sidebar.markdown("---")
st.sidebar.subheader("Kepadatan")
legend_html = """
<div style="margin-bottom: 10px;">
    <div style="display: flex; align-items: center; margin-bottom: 5px;">
        <div style="width: 20px; height: 20px; background-color: #8B6FD5; margin-right: 10px; border: 1px solid gray;"></div><span>Sedang</span>
    </div>
    <div style="display: flex; align-items: center; margin-bottom: 5px;">
        <div style="width: 20px; height: 20px; background-color: #FF6666; margin-right: 10px; border: 1px solid gray;"></div><span>Cukup Padat</span>
    </div>
    <div style="display: flex; align-items: center; margin-bottom: 5px;">
        <div style="width: 20px; height: 20px; background-color: #7CE071; margin-right: 10px; border: 1px solid gray;"></div><span>Padat</span>
    </div>
    <div style="display: flex; align-items: center; margin-bottom: 5px;">
        <div style="width: 20px; height: 20px; background-color: #70BAFF; margin-right: 10px; border: 1px solid gray;"></div><span>Sangat Padat</span>
    </div>
</div>
<hr>
<p style="font-size:0.85rem;"><b>Catatan:</b> Lingkaran dengan <b>garis tepi merah</b> menunjukkan wilayah dengan <i>Growth Rate</i> negatif (penurunan penduduk).</p>
"""
st.sidebar.markdown(legend_html, unsafe_allow_html=True)

#membuat peta
m = folium.Map(location=[-6.9175, 107.6191], zoom_start=12, tiles='CartoDB positron')

#menambahkan batas wilayah
if bandung_geojson:
    folium.GeoJson(
        bandung_geojson,
        name="Batas Administrasi",
        style_function=lambda x: {
            'color': "#8D0000",
            'weight': 15,
            'fillOpacity': 5,
        }
    ).add_to(m)

#menambahkan simbol
if df is not None:
    for i, row in df.iterrows():
        color_hex, label_density = get_density_style(row['kpdtn'])
        opacity, border_color, border_weight = get_growth_style(row['growth'])

#menghitung radius
        radius = math.sqrt(row[tahun_pilihan]) * faktor_radius

        folium.CircleMarker(
            location=[row['Ylat'], row['Xlong']], 
            radius=radius,
            color=border_color,
            weight=border_weight,
            fill=True,
            fill_color=color_hex,
            fill_opacity=opacity,
            tooltip=f"Kelurahan: {row['desa']}",
            popup=(
                f"<div style='width:260px;'>"
                f"<b>Kelurahan {row['desa']}</b><br>"
                f"Jumlah Penduduk: {int(row[tahun_pilihan]):,} jiwa<br>"
                f"Status: {label_density}<br>"
                f"Growth Rate: {row['growth']}%"
                f"</div>"
            ),
            z_index=1000
        ).add_to(m)

#menampilkan peta
st.title("Dinamika Penduduk Kota Bandung")
folium_static(m, width=1100, height=650)
