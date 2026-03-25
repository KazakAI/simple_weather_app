import streamlit as st
import pandas as pd
import requests

df = pd.read_csv('wheather_data.csv')

st.title("Если у вас есть ваши данные о температуре, загрузите их")
st.header("Поле для загрузки ваших данных")

uploaded_file = st.file_uploader("Выберите CSV-файл", type="csv")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.write("Файл загружен, первые 5 строк:")
    st.dataframe(df.head())
else:
    st.info("Новый файл ещё не загружен")

st.header("Наши исторические данные:")
st.dataframe(df.head())

st.title("Погода в городе")
st.header("Выберите город")

cities = sorted(df.city.unique())
city = st.selectbox("Город", cities)

api_key = st.text_input("API-ключ OpenWeatherMap", type="password")

if st.button("Узнать погоду"):
    if not api_key:
        st.warning("Введите API-ключ")
    else:
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric",
            "lang": "ru"
        }
        url = "https://api.openweathermap.org/data/2.5/weather"

        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if response.status_code == 401:
                st.error(f"Ошибка: {data.get('message', 'Неверный API-ключ')}")
            elif response.status_code == 200:
                temp = data["main"]["temp"]
                feels_like = data["main"]["feels_like"]
                description = data["weather"][0]["description"].capitalize()

                st.success(f"Погода в {city}:")
                st.metric("Температура", f"{temp}°C")
                st.metric("Ощущается как", f"{feels_like}°C")
                st.write(f"**Описание:** {description}")
            else:
                st.error(f"Ошибка {response.status_code}: {data.get('message', 'Неизвестная ошибка')}")

        except requests.exceptions.RequestException as e:
            st.error(f"Ошибка соединения: {e}")
