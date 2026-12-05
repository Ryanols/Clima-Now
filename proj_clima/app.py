
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# ==========================================
# CONFIGURAÇÕES DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="ClimaNow",
    page_icon="🌤️",
    layout="wide"
)

# ==========================================
# CONFIGURAÇÃO DA API
# ==========================================

try:
    API_KEY = st.secrets["OPENWEATHER_API_KEY"]
except Exception:
    API_KEY = "291fe9e2ae1079f72237d606b52dcfd3"

# ==========================================
# ESTILO VISUAL
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #0e1726;
        color: white;
    }

    h1, h2, h3, p, label {
        color: white !important;
    }

    div[data-testid="stMetric"] {
        background-color: #192b42;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #294663;
    }

    div[data-testid="stMetricValue"] {
        color: #55c7ff;
    }

    .clima-card {
        background-color: #192b42;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #294663;
    }

    .clima-card h2 {
        color: #55c7ff !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# FUNÇÃO PARA IDENTIFICAR O ÍCONE DO CLIMA
# ==========================================

def identificar_icone(condicao):

    icones = {
        "Clear": "☀️",
        "Clouds": "☁️",
        "Rain": "🌧️",
        "Drizzle": "🌦️",
        "Thunderstorm": "⛈️",
        "Snow": "❄️",
        "Mist": "🌫️",
        "Fog": "🌫️",
        "Haze": "🌫️",
        "Smoke": "🌫️",
        "Dust": "🌪️",
        "Sand": "🌪️"
    }

    return icones.get(condicao, "🌤️")


# ==========================================
# FUNÇÃO PARA CONSULTAR O CLIMA ATUAL
# ==========================================

def consultar_clima(cidade):

    url = "https://api.openweathermap.org/data/2.5/weather"

    parametros = {
        "q": cidade,
        "appid": API_KEY,
        "units": "metric",
        "lang": "pt_br"
    }

    resposta = requests.get(url, params=parametros, timeout=15)

    resposta.raise_for_status()

    return resposta.json()


# ==========================================
# FUNÇÃO PARA CONSULTAR A PREVISÃO
# ==========================================

def consultar_previsao(cidade):

    url = "https://api.openweathermap.org/data/2.5/forecast"

    parametros = {
        "q": cidade,
        "appid": API_KEY,
        "units": "metric",
        "lang": "pt_br"
    }

    resposta = requests.get(url, params=parametros, timeout=15)

    resposta.raise_for_status()

    return resposta.json()


# ==========================================
# FUNÇÃO PARA ORGANIZAR A PREVISÃO POR DIA
# ==========================================

def organizar_previsao(dados):

    previsoes = []

    for item in dados["list"]:

        previsoes.append({
            "Data": item["dt_txt"],
            "Temperatura": item["main"]["temp"],
            "Temperatura mínima": item["main"]["temp_min"],
            "Temperatura máxima": item["main"]["temp_max"],
            "Umidade": item["main"]["humidity"],
            "Condição": item["weather"][0]["description"]
        })

    df = pd.DataFrame(previsoes)

    df["Data"] = pd.to_datetime(df["Data"])

    df["Dia"] = df["Data"].dt.date

    resumo = df.groupby("Dia").agg({
        "Temperatura": "mean",
        "Temperatura mínima": "min",
        "Temperatura máxima": "max",
        "Umidade": "mean"
    }).reset_index()

    return resumo


# ==========================================
# TÍTULO DO APLICATIVO
# ==========================================

st.title("🌤️ ClimaNow")

st.write(
    "Consulte as condições climáticas de qualquer cidade."
)

st.divider()


# ==========================================
# VERIFICAR A CHAVE DA API
# ==========================================

if not API_KEY:

    st.error(
        "A chave da OpenWeather não foi configurada."
    )

    st.info(
        "Configure OPENWEATHER_API_KEY nos Secrets do Streamlit."
    )

    st.stop()


# ==========================================
# HISTÓRICO DE PESQUISAS
# ==========================================

if "historico" not in st.session_state:

    st.session_state.historico = []


# ==========================================
# CAMPO DE PESQUISA
# ==========================================

st.subheader("🔎 Pesquisar cidade")

cidade = st.text_input(
    "Digite o nome da cidade:",
    placeholder="Exemplo: Belo Horizonte"
)

col1, col2 = st.columns([3, 1])

with col1:

    pesquisar = st.button(
        "Consultar clima",
        use_container_width=True
    )

with col2:

    limpar = st.button(
        "Limpar histórico",
        use_container_width=True
    )


# ==========================================
# LIMPAR HISTÓRICO
# ==========================================

if limpar:

    st.session_state.historico = []

    st.success("Histórico apagado!")

    st.rerun()


# ==========================================
# SELECIONAR CIDADE DO HISTÓRICO
# ==========================================

if st.session_state.historico:

    cidade_historico = st.selectbox(
        "Ou escolha uma cidade pesquisada anteriormente:",
        ["Selecione"] + st.session_state.historico
    )

    if cidade_historico != "Selecione":

        if st.button("Pesquisar cidade do histórico"):

            cidade = cidade_historico
            pesquisar = True


# ==========================================
# CONSULTA DOS DADOS
# ==========================================

if pesquisar and cidade:

    try:

        with st.spinner("Consultando informações climáticas..."):

            dados = consultar_clima(cidade)

            previsao = consultar_previsao(cidade)

        nome_cidade = dados["name"]
        pais = dados["sys"]["country"]

        temperatura = dados["main"]["temp"]
        sensacao = dados["main"]["feels_like"]
        umidade = dados["main"]["humidity"]
        pressao = dados["main"]["pressure"]
        vento = dados["wind"]["speed"]

        descricao = dados["weather"][0]["description"]
        condicao = dados["weather"][0]["main"]

        icone = identificar_icone(condicao)

        # Adiciona a cidade ao histórico
        if nome_cidade not in st.session_state.historico:

            st.session_state.historico.insert(0, nome_cidade)

        # Mantém somente as últimas 10 cidades
        st.session_state.historico = (
            st.session_state.historico[:10]
        )

        # ==========================================
        # RESULTADO DO CLIMA ATUAL
        # ==========================================

        st.divider()

        st.subheader(
            f"📍 Clima atual em {nome_cidade} - {pais}"
        )

        st.markdown(
            f"""
            <div class="clima-card">
                <h1>{icone}</h1>
                <h2>{temperatura:.1f} °C</h2>
                <h3>{descricao.capitalize()}</h3>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")

        # ==========================================
        # INDICADORES CLIMÁTICOS
        # ==========================================

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "🌡️ Sensação térmica",
            f"{sensacao:.1f} °C"
        )

        col2.metric(
            "💧 Umidade",
            f"{umidade}%"
        )

        col3.metric(
            "💨 Vento",
            f"{vento} m/s"
        )

        col4.metric(
            "📊 Pressão",
            f"{pressao} hPa"
        )

        # ==========================================
        # PREVISÃO PARA OS PRÓXIMOS DIAS
        # ==========================================

        st.divider()

        st.subheader("📅 Previsão para os próximos dias")

        df_previsao = organizar_previsao(previsao)

        st.dataframe(
            df_previsao,
            use_container_width=True,
            hide_index=True
        )

        # ==========================================
        # GRÁFICO DE TEMPERATURA
        # ==========================================

        st.divider()

        st.subheader("📈 Gráfico de temperatura")

        grafico = px.line(
            df_previsao,
            x="Dia",
            y=[
                "Temperatura",
                "Temperatura mínima",
                "Temperatura máxima"
            ],
            markers=True,
            title="Variação da temperatura nos próximos dias"
        )

        grafico.update_layout(
            template="plotly_dark",
            xaxis_title="Data",
            yaxis_title="Temperatura (°C)",
            legend_title="Temperaturas"
        )

        st.plotly_chart(
            grafico,
            use_container_width=True
        )

        st.success("Consulta realizada com sucesso!")

    except requests.exceptions.HTTPError as erro:

        if erro.response is not None and erro.response.status_code == 404:

            st.error(
                "Cidade não encontrada. Confira o nome digitado."
            )

        elif erro.response is not None and erro.response.status_code == 401:

            st.error(
                "Chave da API inválida ou ainda não ativada."
            )

        else:

            st.error(
                f"Erro ao consultar a API: {erro}"
            )

    except requests.exceptions.Timeout:

        st.error(
            "A consulta demorou demais. Tente novamente."
        )

    except requests.exceptions.RequestException:

        st.error(
            "Não foi possível conectar à OpenWeather."
        )

    except Exception as erro:

        st.error(
            f"Ocorreu um erro inesperado: {erro}"
        )


# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "ClimaNow | Aplicativo desenvolvido em Python e Streamlit "
    "utilizando a API OpenWeather."
)
