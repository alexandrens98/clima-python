from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Clima Tempo</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 24px;
      font-family: Arial, sans-serif;
      color: #fff;
      background: linear-gradient(145deg, #123c69, #1e81b0, #76c7c0);
    }
    main {
      width: min(100%, 520px);
      padding: 32px;
      border: 1px solid #ffffff55;
      border-radius: 24px;
      background: #ffffff20;
      box-shadow: 0 16px 48px #06233a55;
      backdrop-filter: blur(12px);
    }
    h1 { margin: 0 0 8px; }
    p { line-height: 1.5; }
    form { display: flex; gap: 8px; margin: 24px 0; }
    input, button {
      border: 0;
      border-radius: 10px;
      padding: 13px 15px;
      font-size: 1rem;
    }
    input { min-width: 0; flex: 1; }
    button { color: #123c69; background: #fff; font-weight: bold; cursor: pointer; }
    button:hover { background: #e6f7ff; }
    .card {
      padding: 20px;
      border-radius: 16px;
      background: #ffffff22;
    }
    .temp { margin: 8px 0; font-size: 3.5rem; font-weight: bold; }
    .error { color: #ffe0dc; }
    small { opacity: .85; }
  </style>
</head>
<body>
  <main>
    <h1>Clima Tempo ☀️</h1>
    <p>Veja as condições atuais da sua cidade.</p>

    <form method="post">
      <input name="cidade" placeholder="Digite uma cidade" value="{{ cidade }}" required>
      <button type="submit">Buscar</button>
    </form>

    {% if erro %}
      <p class="error">{{ erro }}</p>
    {% endif %}

    {% if clima %}
      <section class="card">
        <h2>{{ clima.cidade }}</h2>
        <div class="temp">{{ clima.temperatura }}°C</div>
        <p>{{ clima.descricao }}</p>
        <p>Sensação térmica: {{ clima.sensacao }}°C</p>
        <p>Umidade: {{ clima.umidade }}% · Vento: {{ clima.vento }} km/h</p>
        <small>Dados atuais fornecidos pelo Open-Meteo</small>
      </section>
    {% endif %}
  </main>
</body>
</html>
"""

DESCRICOES = {
    0: "Céu limpo",
    1: "Predominantemente limpo",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Neblina com geada",
    51: "Garoa leve",
    53: "Garoa moderada",
    55: "Garoa intensa",
    61: "Chuva leve",
    63: "Chuva moderada",
    65: "Chuva intensa",
    71: "Neve leve",
    73: "Neve moderada",
    75: "Neve intensa",
    80: "Pancadas de chuva leves",
    81: "Pancadas de chuva moderadas",
    82: "Pancadas de chuva fortes",
    95: "Trovoadas",
}

def buscar_clima(cidade):
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": cidade, "count": 1, "language": "pt", "format": "json"},
        timeout=10,
    )
    geo.raise_for_status()
    resultados = geo.json().get("results", [])
    if not resultados:
        return None

    local = resultados[0]
    resposta = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": local["latitude"],
            "longitude": local["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "timezone": "auto",
        },
        timeout=10,
    )
    resposta.raise_for_status()
    atual = resposta.json()["current"]

    return {
        "cidade": f'{local["name"]}, {local.get("country", "")}',
        "temperatura": round(atual["temperature_2m"]),
        "sensacao": round(atual["apparent_temperature"]),
        "umidade": atual["relative_humidity_2m"],
        "vento": round(atual["wind_speed_10m"]),
        "descricao": DESCRICOES.get(atual["weather_code"], "Condição não informada"),
    }

@app.route("/", methods=["GET", "POST"])
def inicio():
    cidade = ""
    clima = None
    erro = None

    if request.method == "POST":
        cidade = request.form.get("cidade", "").strip()
        try:
            clima = buscar_clima(cidade)
            if clima is None:
                erro = "Não encontrei essa cidade. Confira o nome e tente novamente."
        except requests.RequestException:
            erro = "Não consegui acessar o serviço de clima. Verifique sua conexão e tente de novo."

    return render_template_string(HTML, cidade=cidade, clima=clima, erro=erro)

if __name__ == "__main__":
    app.run(debug=True)