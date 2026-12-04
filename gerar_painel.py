r"""
Gera o "Painel de Resultados" em ESTILO APRESENTAÇÃO — cada seção ocupa a
tela inteira (como um slide), navega com setas do teclado / clique / swipe,
igual à reunião de fechamento mensal que virava PowerPoint. Autocontido
(CSS/JS inline), pronto pra Artifact ou GitHub Pages.
"""

import base64
import json
import os

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DADOS = os.path.join(PASTA_BASE, "dados.json")
CAMINHO_SAIDA = os.path.join(PASTA_BASE, "painel.html")

# Reaproveita as fotos e o logo já cadastrados no painel_pilares.
PASTA_FOTOS_SUPERVISORES = os.path.join(PASTA_BASE, "..", "painel_pilares", "fotos_supervisores")
PASTA_FOTOS_RCAS = os.path.join(PASTA_BASE, "..", "painel_pilares", "fotos_rcas")
CAMINHO_LOGO = os.path.join(PASTA_BASE, "..", "painel_pilares", "logo_tet.png")


PASTA_EMBLEMAS = os.path.join(PASTA_BASE, "emblemas")
CAMINHO_LOGO_FRIATO = os.path.join(PASTA_EMBLEMAS, "logo_friato.png")
NOMES_EMBLEMAS = ["gladiadores", "vencedores", "imperadores", "aguia", "invictus", "veteranos", "supremos", "titans", "falcao"]
CAMINHO_PRODUTOS_FRIATO = os.path.join(PASTA_BASE, "imagens", "produtos_friato.png")
CAMINHO_VENDEDOR_TROFEU = os.path.join(PASTA_BASE, "imagens", "vendedor_trofeu.png")
CAMINHO_GRAMADO = os.path.join(PASTA_BASE, "imagens", "gramado_churrascaria.png")
CAMINHO_RESTAURANTE_INTERIOR = os.path.join(PASTA_BASE, "imagens", "restaurante_interior.png")
CAMINHO_RESTAURANTE_BUFFET = os.path.join(PASTA_BASE, "imagens", "restaurante_buffet.png")


def _logo_data_uri():
    if not os.path.exists(CAMINHO_LOGO):
        return ""
    with open(CAMINHO_LOGO, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def _imagem_data_uri(caminho):
    if not os.path.exists(caminho):
        return ""
    with open(caminho, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def _fotos_json(pasta, com_subpastas):
    fotos = {}
    if not os.path.isdir(pasta):
        return json.dumps(fotos, ensure_ascii=False)
    origens = []
    if com_subpastas:
        for nome_pasta in os.listdir(pasta):
            caminho = os.path.join(pasta, nome_pasta)
            if os.path.isdir(caminho):
                origens.append(caminho)
    else:
        origens.append(pasta)
    for origem in origens:
        for nome_arquivo in os.listdir(origem):
            nome, ext = os.path.splitext(nome_arquivo)
            if ext.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            tipo_mime = "image/png" if ext.lower() == ".png" else "image/jpeg"
            with open(os.path.join(origem, nome_arquivo), "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            fotos[nome.upper().strip()] = f"data:{tipo_mime};base64,{b64}"
    return json.dumps(fotos, ensure_ascii=False)


PASTA_EXCELENCIA = os.path.join(PASTA_BASE, "imagens", "excelencia")


def _excelencia_slides_json():
    """Slides da apresentação da Campanha Excelência, exportados do PowerPoint como slide1.jpg, slide2.jpg…"""
    if not os.path.isdir(PASTA_EXCELENCIA):
        return "[]"
    arqs = sorted((f for f in os.listdir(PASTA_EXCELENCIA) if f.lower().endswith(".jpg")),
                  key=lambda f: int("".join(c for c in f if c.isdigit()) or 0))
    uris = []
    for f in arqs:
        with open(os.path.join(PASTA_EXCELENCIA, f), "rb") as arq:
            uris.append("data:image/jpeg;base64," + base64.b64encode(arq.read()).decode("ascii"))
    return json.dumps(uris)


_EXCELENCIA_SLIDES_JSON = _excelencia_slides_json()

# 01/12/2026: bloco LOGÍSTICA da pauta = slides de devolução da equipe GYN (mês fechado, rotina 1311), exportados
# do PowerPoint Devolucoes_GYN_13slides_v7 (slides 10 a 13) como imagens/logistica/slide1.jpg…
PASTA_LOGISTICA = os.path.join(PASTA_BASE, "imagens", "logistica")


def _logistica_slides_json():
    if not os.path.isdir(PASTA_LOGISTICA):
        return "[]"
    arqs = sorted((f for f in os.listdir(PASTA_LOGISTICA) if f.lower().endswith(".jpg")),
                  key=lambda f: int("".join(c for c in f if c.isdigit()) or 0))
    uris = []
    for f in arqs:
        with open(os.path.join(PASTA_LOGISTICA, f), "rb") as arq:
            uris.append("data:image/jpeg;base64," + base64.b64encode(arq.read()).decode("ascii"))
    return json.dumps(uris)


_LOGISTICA_SLIDES_JSON = _logistica_slides_json()

# Prints da Proposta Digital (tirados do app em 06/11/2026, celular 390px),
# usados no bloco de treinamento que os supervisores apresentam.
PASTA_PROPOSTA_DIGITAL = os.path.join(PASTA_BASE, "imagens", "proposta_digital")


def _proposta_digital_json():
    uris = {}
    if os.path.isdir(PASTA_PROPOSTA_DIGITAL):
        for f in sorted(os.listdir(PASTA_PROPOSTA_DIGITAL)):
            if f.lower().endswith(".jpg"):
                with open(os.path.join(PASTA_PROPOSTA_DIGITAL, f), "rb") as arq:
                    uris[os.path.splitext(f)[0]] = "data:image/jpeg;base64," + base64.b64encode(arq.read()).decode("ascii")
    return json.dumps(uris)


_PROPOSTA_DIGITAL_JSON = _proposta_digital_json()
_FOTOS_SUPERVISORES_JSON = _fotos_json(PASTA_FOTOS_SUPERVISORES, com_subpastas=False)
_FOTOS_RCAS_JSON = _fotos_json(PASTA_FOTOS_RCAS, com_subpastas=True)
_LOGO_URI = _logo_data_uri()
_LOGO_FRIATO_URI = _imagem_data_uri(CAMINHO_LOGO_FRIATO)
_EMBLEMAS_JSON = json.dumps(
    {nome: _imagem_data_uri(os.path.join(PASTA_EMBLEMAS, f"{nome}.png")) for nome in NOMES_EMBLEMAS},
    ensure_ascii=False,
)
_PRODUTOS_FRIATO_URI = _imagem_data_uri(CAMINHO_PRODUTOS_FRIATO)
_VENDEDOR_TROFEU_URI = _imagem_data_uri(CAMINHO_VENDEDOR_TROFEU)
_GRAMADO_URI = _imagem_data_uri(CAMINHO_GRAMADO)
_RESTAURANTE_INTERIOR_URI = _imagem_data_uri(CAMINHO_RESTAURANTE_INTERIOR)
_RESTAURANTE_BUFFET_URI = _imagem_data_uri(CAMINHO_RESTAURANTE_BUFFET)

TEMPLATE = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Painel de Resultados — Equipe GYN</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto+Slab:wght@700;900&display=swap" rel="stylesheet">
<style>
:root {
  /* Paleta extraída do PowerPoint original (tema + slides): fundo branco,
     vermelho T&T (BF2B24) nos títulos, dourado (F3C500) nos destaques de
     troféu, creme (FFECB3) nos cartões de vitrine. */
  --bg: #FFFFFF; --surface: #FFFFFF; --surface-2: #F7F4EE; --border: #E6E1D6;
  --ink: #1A1A1A; --ink-soft: #55524C; --ink-faint: #8A867C;
  --accent: #BF2B24; --good: #196B24; --warn: #E97132; --bad: #BF2B24;
  --gold: #F3C500; --creme: #FFECB3;
}
* { box-sizing: border-box; }
html, body { height: 100%; }
body {
  margin: 0; background: var(--bg); color: var(--ink); overflow: hidden;
  font-family: ui-sans-serif, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
h1, h2, .eyebrow, .destaque-nome, .capa-linha {
  font-family: "Roboto Slab", Georgia, "Times New Roman", ui-serif, serif;
}

.slides { height: 100vh; width: 100vw; position: relative; }
.slide {
  position: absolute; inset: 0; display: flex; flex-direction: column;
  align-items: center; justify-content: center; padding: 40px 6vw;
  opacity: 0; pointer-events: none; transition: opacity 0.35s ease;
  text-align: center;
}
.slide.active { opacity: 1; pointer-events: auto; }

.eyebrow { font-size: 14px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; color: var(--accent); margin-bottom: 10px; }
.slide h1 { font-size: clamp(32px, 5vw, 58px); font-weight: 800; margin: 0 0 6px; letter-spacing: -0.01em; }
.slide h2 { font-size: clamp(24px, 3.4vw, 38px); font-weight: 800; margin: 0 0 28px; }
.slide .sub { color: var(--ink-soft); font-size: clamp(15px, 1.6vw, 19px); margin: 0 0 8px; }

/* Capa — replica o slide 1 do PowerPoint: título vermelho em 3 linhas
   (evento / mês / ano) + logo T&T dentro de um anel prateado com sombra. */
.capa-titulo { margin: 0 0 24px; line-height: 1.12; }
.capa-linha { display: block; font-size: clamp(26px, 4.6vw, 48px); font-weight: 900; color: var(--accent); letter-spacing: 0.01em; }
.capa-linha.ano { font-size: clamp(18px, 3.1vw, 32px); }
.capa .logo-anel { display: flex; align-items: center; justify-content: center; }
.capa .logo-anel img {
  width: auto; height: clamp(120px, 28vh, 220px); max-width: 60vw;
  filter: drop-shadow(0 14px 24px rgba(26,26,26,0.3));
}

/* Divisor de seção — réplica do slide 2 (Cronograma): faixa preta horizontal
   com título branco centralizado, resto da tela em branco. Mesmo padrão
   visual usado nos slides de abertura de cada bloco do PowerPoint. */
.slide.divisor { justify-content: flex-start; padding: 0; }
.divisor-faixa {
  position: absolute; top: 9.5%; left: 0; width: 100%; height: 10.8%;
  background: #000000; display: flex; align-items: center; justify-content: center;
  padding: 0 6vw;
}
.divisor-faixa h1 {
  margin: 0; color: #FFFFFF; font-size: clamp(28px, 3.4vw, 56px); font-weight: 800;
  text-transform: uppercase; letter-spacing: 0.01em;
}

/* Cronograma da Reunião — pauta da reunião de fechamento, réplica da
   planilha de pauta (T&T Goiânia): cabeçalho com logos, faixa
   data/horário, linha Meet/Coordenador, Diretoria/Convidados, e a
   tabela O QUÊ/QUEM/COMO/TEMPO/OBSERVAÇÕES. */
.cronograma-conteudo {
  width: 100%; max-width: 1180px; margin: 21vh auto 0; padding: 0 24px;
  display: flex; flex-direction: column; font-size: 12.5px; text-align: left;
}
.cronograma-topo {
  display: flex; align-items: center; justify-content: space-between;
  border: 2px solid #000; border-bottom: none; padding: 6px 18px;
}
.cronograma-topo img { height: 58px; width: auto; }
.cronograma-topo h2 {
  margin: 0; font-size: clamp(18px, 2.4vw, 28px); font-weight: 900; font-style: italic;
  letter-spacing: 0.01em;
}
.cronograma-linha2 { display: flex; border: 2px solid #000; }
.cronograma-linha2 .data {
  flex: 0 0 220px; background: var(--gold); text-align: center; font-weight: 800;
  padding: 8px; border-right: 2px solid #000;
}
.cronograma-linha2 .horario { flex: 1; background: #C6E0B4; text-align: center; font-weight: 800; padding: 8px; }
.cronograma-linha3 {
  display: flex; align-items: center; justify-content: space-between;
  border: 2px solid #000; border-top: none; padding: 6px 18px;
}
.cronograma-linha3 .meet { color: var(--accent); font-weight: 800; }
.cronograma-linha3 .coord span { color: var(--accent); font-weight: 800; }
.cronograma-linha4, .cronograma-linha5 {
  border: 2px solid #000; border-top: none; text-align: center; font-weight: 800;
  color: var(--accent); padding: 5px; font-size: 12px;
}
.tabela-cronograma { width: 100%; border-collapse: collapse; border: 2px solid #000; border-top: none; }
.tabela-cronograma th {
  background: #D9D9D9; border: 1px solid #000; padding: 5px 8px; font-weight: 800; font-size: 11.5px;
}
.tabela-cronograma td { border: 1px solid #000; padding: 5px 8px; font-weight: 700; text-align: center; }
.tabela-cronograma td:nth-child(1), .tabela-cronograma td:nth-child(2) { text-align: left; }

/* Encerramento — último slide (réplica do slide final do PowerPoint):
   logo T&T centralizada, "Obrigado!" em vermelho, "Boas Venda!" em verde. */
.slide.encerramento { flex-direction: column; gap: 30px; }
.encerramento img.logo-tt { height: clamp(110px, 20vh, 170px); width: auto; filter: drop-shadow(0 10px 18px rgba(26,26,26,0.2)); }
.encerramento .obrigado { margin: 0; color: var(--accent); font-weight: 900; font-size: clamp(34px, 5vw, 58px); }
.encerramento .boas-venda { margin: 36px 0 0; color: var(--good); font-weight: 900; font-size: clamp(34px, 5vw, 58px); }

/* Título com linha vermelha embaixo — réplica do slide 3 (Novos
   Colaboradores): título vermelho maiúsculo + barra fina vermelha centrada. */
.titulo-com-linha { margin: 0 0 32px; }
.titulo-com-linha h1 {
  color: var(--accent); font-size: clamp(28px, 4.2vw, 46px); font-weight: 800;
  margin: 0 0 10px; text-transform: uppercase; letter-spacing: 0.01em;
}
.titulo-com-linha .linha { width: 260px; max-width: 55vw; height: 4px; background: var(--accent); margin: 0 auto; border-radius: 2px; }

/* Ilustração "quatro peças se encaixando" (substitui a foto de banco de
   imagens do PPT original) — grade 2x2 nas cores da marca, cada peça com um
   canto arredondado maior apontando pra fora, sugerindo encaixe. */
.novos-colab-img {
  display: grid; grid-template-columns: repeat(2, 1fr); grid-template-rows: repeat(2, 1fr);
  gap: 10px; width: 300px; height: 300px; max-width: 60vw; max-height: 60vw;
}
.novos-colab-img .peca { box-shadow: 0 10px 24px rgba(26,26,26,0.18); }
.novos-colab-img .peca:nth-child(1) { background: var(--accent); border-radius: 22px 22px 22px 64px; }
.novos-colab-img .peca:nth-child(2) { background: var(--ink); border-radius: 22px 22px 64px 22px; }
.novos-colab-img .peca:nth-child(3) { background: var(--gold); border-radius: 22px 64px 22px 22px; }
.novos-colab-img .peca:nth-child(4) { background: var(--ink-soft); border-radius: 64px 22px 22px 22px; }

/* Evolução Anual GYN — réplica dos slides de tabela mensal: logos T&T nos
   dois cantos superiores, título vermelho centralizado, e a tabela do ano
   (faturamento ou indicadores operacionais) igual à planilha do PowerPoint. */
.slide.evolucao { justify-content: flex-start; padding-top: 34px; }
.evolucao-logo { position: absolute; top: 14px; }
.evolucao-logo.esq { left: 20px; }
.evolucao-logo.dir { right: 20px; }
.evolucao-logo img {
  width: 170px; height: auto; max-width: 16vw;
  filter: drop-shadow(0 8px 14px rgba(26,26,26,0.3));
}
.evolucao-titulo {
  color: var(--accent); font-weight: 800; text-transform: uppercase;
  font-size: clamp(22px, 3vw, 36px); margin: 0 0 16px;
}
.tabela-evolucao {
  width: 100%; max-width: 980px; border-collapse: collapse;
  font-size: clamp(10.5px, 1.05vw, 13px);
}
.tabela-evolucao caption {
  background: var(--good); color: #fff; font-weight: 800; padding: 7px;
  text-transform: uppercase; letter-spacing: 0.03em; caption-side: top;
}
.tabela-evolucao th {
  background: var(--surface-2); border: 1px solid var(--border);
  padding: 5px 7px; font-weight: 800; text-transform: uppercase; font-size: 0.82em;
}
.tabela-evolucao td {
  border: 1px solid var(--border); padding: 4px 7px; text-align: center;
  font-variant-numeric: tabular-nums;
}
.tabela-evolucao td.mes, .tabela-evolucao th:first-child { text-align: left; font-weight: 700; }
.tabela-evolucao td.neg { color: var(--accent); font-weight: 700; }
.tabela-evolucao tr.total td { background: var(--good); color: #fff; font-weight: 800; }

/* Resultado 4 Pilares — divisor do bloco (réplica do slide "TIME T&T
   GYN"): logos Friato/T&T nos cantos, subtítulo vermelho, nome do time
   gigante, e a fileira de brasões das equipes dos supervisores embaixo. */
.slide.pilares-capa { justify-content: flex-start; padding-top: 34px; padding-bottom: 22px; }
.slide.pilares-capa .emblemas-row { margin-top: auto; }
.pilares-capa .logo-topo { position: absolute; top: 20px; }
.pilares-capa .logo-topo.esq { left: 24px; }
.pilares-capa .logo-topo.dir { right: 24px; }
.pilares-capa .logo-topo img { height: 130px; width: auto; filter: drop-shadow(0 6px 12px rgba(26,26,26,0.25)); }
.pilares-capa-meio { display: flex; flex-direction: column; align-items: center; }
.pilares-capa .subtitulo {
  color: var(--accent); font-weight: 800; text-transform: uppercase;
  font-size: clamp(18px, 2.3vw, 28px); margin: 0 0 4px;
}
.pilares-capa .titulo-time {
  color: #EE0000; font-weight: 900; text-transform: uppercase; line-height: 1.05;
  font-size: clamp(32px, 5.6vw, 62px); margin: 0;
}
.emblemas-row {
  display: flex; gap: 18px; align-items: center; justify-content: center; flex-wrap: wrap;
  width: 100%; max-width: 1040px; padding: 20px; box-sizing: border-box;
  border: 1px solid var(--border); border-radius: 16px; background: var(--surface-2);
}
.emblemas-row .emblema {
  width: clamp(90px, 12vw, 150px); height: clamp(90px, 12vw, 150px); border-radius: 14px; background: #fff;
  box-shadow: 0 4px 14px rgba(26,26,26,0.2); border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center; overflow: hidden;
  padding: 0; font: inherit; -webkit-tap-highlight-color: transparent;
}
.emblemas-row .emblema img { width: 100%; height: 100%; object-fit: contain; }
.emblemas-row button.emblema { cursor: pointer; transition: transform 0.15s ease, box-shadow 0.15s ease; }
.emblemas-row button.emblema:hover { transform: translateY(-4px) scale(1.04); box-shadow: 0 8px 20px rgba(26,26,26,0.28); border-color: var(--gold); }
.voltar-completo {
  position: fixed; top: 20px; left: 24px; z-index: 30; display: none;
  align-items: center; gap: 8px; background: var(--accent); color: #fff; border: none;
  border-radius: 999px; padding: 10px 18px; font-weight: 800; font-size: 13px; cursor: pointer;
  box-shadow: 0 4px 14px rgba(26,26,26,0.25);
}
.voltar-completo.visivel { display: inline-flex; }
.voltar-completo:hover { background: #9e211c; }

/* Divisor de cada supervisor (réplica dos slides "SUPERVISOR X"): fundo
   escuro gradiente (era um degradê preto->teal gerado pelo Designer do
   PowerPoint), título branco, e o trio foto do supervisor + logo Friato +
   brasão da equipe. */
.slide.supervisor-capa { background: linear-gradient(135deg, #04141f 0%, #0b3a52 55%, #156082 100%); }
.supervisor-capa h1 { color: #fff; font-size: clamp(26px, 3.8vw, 44px); font-weight: 800; text-transform: uppercase; margin: 0 0 36px; }
.supervisor-capa .trio { display: flex; align-items: center; justify-content: center; gap: 32px; flex-wrap: wrap; margin-bottom: 30px; }
.supervisor-capa .quadro {
  width: 180px; height: 180px; border-radius: 16px; background: #fff; overflow: hidden;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 10px 30px rgba(0,0,0,0.4);
}
.supervisor-capa .quadro img { width: 100%; height: 100%; object-fit: cover; }
.supervisor-capa .quadro.contido img { object-fit: contain; padding: 14px; }
.supervisor-capa .quadro-fallback {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
  font-size: 56px; font-weight: 800; background: var(--surface-2); color: var(--ink-soft);
}
.supervisor-capa .subtitulo-nome { color: #fff; font-weight: 800; text-transform: uppercase; font-size: clamp(18px, 2.2vw, 26px); }

/* Slide individual de cada RCA (réplica das telas "RCA: X - NOME" do
   PowerPoint) — mesmo padrão visual de barras do Painel do Gerente
   (painel_pilares), com foto do vendedor, logo Friato e brasão da equipe. */
.slide.rca-slide { justify-content: flex-start; padding-top: 12px; }
/* 07/11: logos menores e resultados maiores (pedido do Edmar durante a reunião) */
.rca-topo { position: relative; width: 100%; display: flex; align-items: center; justify-content: center; margin-bottom: 2px; min-height: clamp(60px, 11vh, 96px); }
.rca-topo img { position: absolute; height: clamp(50px, 9vh, 76px); width: auto; }
.rca-topo .rca-logo-friato { left: 0; }
.rca-topo .rca-emblema { right: 0; height: clamp(60px, 11vh, 96px); }
.slide h1.rca-titulo, .rca-titulo { color: var(--accent); font-size: clamp(22px, 2.6vw, 36px); font-weight: 800; text-transform: uppercase; margin: 0; line-height: 1.1; padding: 0 clamp(80px, 13vw, 190px); }
.rca-perfil { display: flex; flex-direction: column; align-items: center; margin: 2px 0 1.4vh; }
.rca-perfil .avatar {
  width: clamp(68px, 13vh, 124px); height: clamp(68px, 13vh, 124px); border-radius: 50%; object-fit: cover;
  border: 4px solid var(--gold); box-shadow: 0 4px 12px rgba(26,26,26,0.2);
}
.rca-perfil .avatar-fallback {
  width: clamp(68px, 13vh, 124px); height: clamp(68px, 13vh, 124px); border-radius: 50%; border: 4px solid var(--gold);
  display: flex; align-items: center; justify-content: center;
  font-size: 36px; font-weight: 800; background: var(--surface-2); color: var(--ink-soft);
}
.rca-perfil .rca-nome { font-weight: 800; font-size: clamp(19px, min(2.4vw, 4vh), 30px); margin-top: 4px; line-height: 1.15; }
.rca-perfil .rca-sub { color: var(--ink-soft); font-size: clamp(13px, 1.2vw, 16px); }
.rca-pilares { width: 100%; max-width: min(1000px, 94%); display: flex; flex-direction: column; gap: clamp(4px, 1.3vh, 16px); }
.rca-stat {
  width: 100%; max-width: min(1000px, 94%); display: flex; justify-content: space-between;
  font-weight: 800; font-size: clamp(15px, 1.6vw, 20px); margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--border);
}
.pilar-linha .topo { display: flex; justify-content: space-between; align-items: baseline; font-weight: 800; font-size: clamp(15px, min(1.8vw, 3vh), 23px); }
.pilar-linha .track { height: clamp(8px, 1.5vh, 15px); border-radius: 999px; background: var(--surface-2); overflow: hidden; margin: 4px 0 3px; }
.pilar-linha .fill { height: 100%; border-radius: 999px; }
.pilar-linha .sub { font-size: clamp(14px, min(1.6vw, 2.7vh), 21px); font-weight: 700; color: var(--ink-soft); }
.rca-rodape { color: var(--accent); font-weight: 800; text-transform: uppercase; margin-top: 1.2vh; font-size: clamp(15px, min(1.8vw, 3vh), 22px); }

/* Legenda "RECOMPRA" — regra fixa de leitura das tabelas de recompra por
   equipe (>=30% grave, 20-29% precisa baixar, <20% no caminho do ideal). */
.recompra-legenda-lista { width: 100%; max-width: 820px; display: flex; flex-direction: column; gap: 34px; }
.recompra-legenda-linha { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; font-weight: 800; font-size: clamp(15px, 1.9vw, 22px); text-align: left; color: var(--ink); }
.recompra-legenda-linha .bullet { font-size: 1.4em; }
.recompra-legenda-linha .badge { padding: 2px 12px; border-radius: 4px; }
.recompra-legenda-linha .badge.bad { background: var(--bad); color: #fff; }
.recompra-legenda-linha .valor.bad { color: var(--bad); }
.recompra-legenda-linha .valor.warn { color: var(--bad); }
.recompra-legenda-linha .msg.bad { color: var(--bad); }
.recompra-legenda-linha .msg.warn { color: var(--warn); }
.recompra-legenda-linha .msg.good, .recompra-legenda-linha .valor.good { color: var(--good); }

/* Comissão Extra de 2% Thermoprocessado — ranking dos RCAs que bateram o
   prêmio (thermo.premio > 0), puxado direto do painel_pilares. Layout de
   2 colunas (título à esquerda, tabela à direita), igual ao slide original. */
.slide.comissao { justify-content: flex-start; padding-top: 30px; }
.comissao-corpo { display: flex; flex-direction: column; align-items: center; gap: 22px; width: 100%; }
.comissao-titulo { text-align: center; margin-bottom: 4px; }
.comissao-titulo div { font-weight: 800; font-size: clamp(18px, 2.2vw, 28px); color: var(--ink); text-transform: uppercase; line-height: 1.15; letter-spacing: 0.03em; }
.comissao-titulo .pct-destaque { color: var(--good); font-size: clamp(22px, 2.8vw, 34px); }
.comissao-titulo::after {
  content: ""; display: block; width: 60px; height: 4px; border-radius: 2px; margin: 14px auto 0;
  background: linear-gradient(90deg, var(--good), var(--gold));
}
.tabela-comissao {
  width: 100%; max-width: 760px; border-collapse: separate; border-spacing: 0;
  font-size: clamp(10.5px, 1vw, 13px); border-radius: 14px; overflow: hidden;
  box-shadow: 0 6px 22px rgba(26,26,26,0.1); border: 1px solid var(--border);
}
.tabela-comissao th {
  background: linear-gradient(135deg, var(--good), #147a4b); color: #fff; border: none; padding: 10px 14px;
  text-transform: uppercase; font-weight: 800; text-align: left; letter-spacing: 0.02em;
}
.tabela-comissao td { border: none; border-top: 1px solid var(--border); padding: 8px 14px; }
.tabela-comissao tbody tr:nth-child(even) { background: var(--surface-2); }
.tabela-comissao tbody tr:hover { background: var(--creme); }
.tabela-comissao td.cod { text-align: center; font-weight: 700; color: var(--ink-soft); }
.tabela-comissao td.valor { text-align: right; font-weight: 800; color: var(--good); font-variant-numeric: tabular-nums; }

/* Comissão Extra de 1% Industrializado Friato — mesma cara do Thermo, com a
   regra embaixo do título e as colunas que mostram que o RCA passou nela. */
.comissao-regra { margin-top: -10px; text-align: center; font-size: clamp(11px, 1.1vw, 14px); color: var(--ink-soft); }
.comissao-regra b { color: var(--ink); }
.tabela-comissao.larga { max-width: 980px; }
.tabela-comissao.larga td { padding-top: 5px; padding-bottom: 5px; }
.tabela-comissao.larga td:nth-child(2) { text-align: left; }
.tabela-comissao th.num, .tabela-comissao td.num { text-align: right; font-variant-numeric: tabular-nums; }
.tabela-comissao tfoot td { border-top: 2px solid var(--good); padding: 10px 14px; font-weight: 800; background: var(--surface-2); }

/* Recompra por equipe — réplica das tabelas "RECOMPRA EQUIPE X": >=30%
   grave (destaque vermelho), 20-29% atenção (texto vermelho simples),
   <20% no caminho (destaque verde) — regra do slide "RECOMPRA" do PPT. */
.recompra-titulo { color: #1A1A1A; font-weight: 800; text-transform: uppercase; font-size: clamp(22px, 3vw, 36px); margin: 0 0 24px; }
.tabela-recompra { width: 100%; max-width: 820px; border-collapse: collapse; font-size: clamp(12px, 1.2vw, 16px); border: 2px solid #1A1A1A; }
.tabela-recompra th, .tabela-recompra td { border: 1px solid #1A1A1A; padding: 8px 14px; text-align: center; }
.tabela-recompra th { color: #1B3A8C; font-weight: 800; background: #fff; }
.tabela-recompra th:first-child, .tabela-recompra td.nome-col { text-align: left; color: #1A1A1A; font-weight: 800; }
.tabela-recompra td.pct { color: var(--accent); font-weight: 800; }
.tabela-recompra td.pct.alerta { background: #F7C9C9; }
.tabela-recompra td.pct.baixo { background: #C9F0D8; }
.tabela-recompra tr.total td { font-weight: 800; }
.sem-ganhadores {
  margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 14px;
  background: var(--surface); border: 1px solid var(--border); border-radius: 20px;
  padding: 44px 60px; box-shadow: 0 10px 30px rgba(26,26,26,0.08);
}
.sem-ganhadores .icone-vazio {
  width: 56px; height: 56px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  background: var(--surface-2); font-size: 26px;
}
.sem-ganhadores .texto-vazio {
  font-weight: 800; font-size: clamp(18px, 2.2vw, 26px); color: var(--ink-soft); text-transform: uppercase; letter-spacing: 0.02em;
}
.sem-ganhadores .sub-vazio { font-size: 13px; color: var(--ink-faint); font-weight: 600; text-transform: none; }

/* Divisor "Realizado Departamentos" — título vermelho em 2 linhas + foto
   real dos produtos Friato (extraída do PowerPoint) ocupando a metade
   inferior do slide, igual ao original. */
.slide.departamentos-capa { padding: 0; justify-content: flex-start; }
.departamentos-capa .logo-topo { position: absolute; top: 20px; z-index: 2; }
.departamentos-capa .logo-topo.esq { left: 24px; }
.departamentos-capa .logo-topo.dir { right: 24px; }
.departamentos-capa .logo-topo img { height: 120px; width: auto; filter: drop-shadow(0 6px 12px rgba(26,26,26,0.25)); }
.departamentos-capa .titulo-wrap { padding: 60px 8vw 30px; text-align: center; }
.departamentos-capa h1 {
  color: var(--accent); font-weight: 800; text-transform: uppercase; line-height: 1.18;
  font-size: clamp(22px, 3.4vw, 40px); margin: 0;
}
.departamentos-capa .foto-produtos { width: 100%; flex: 1; overflow: hidden; }
.departamentos-capa .foto-produtos img { width: 100%; height: 100%; object-fit: cover; display: block; }

/* Equipe X — Realizado Departamentos: tabela larga com uma coluna por
   categoria (mínimo no cabeçalho, cor por bateu/não bateu). */
.tabela-departamentos { width: 100%; max-width: 1150px; border-collapse: collapse; font-size: clamp(12px, 1.1vw, 16px); }
.tabela-departamentos th, .tabela-departamentos td { border: 1px solid var(--border); padding: 7px 9px; text-align: center; }
.tabela-departamentos thead tr.linha-minimo th { color: var(--accent); font-weight: 800; border: 2px solid var(--accent); background: #fff; }
.tabela-departamentos thead tr.linha-categoria th { background: var(--surface-2); font-weight: 800; text-transform: uppercase; }
.tabela-departamentos td.nome-col, .tabela-departamentos th.corner { text-align: left; font-weight: 800; }
.tabela-departamentos td.bateu { color: var(--good); font-weight: 800; background: #E1F5EA; }
.tabela-departamentos td.nao-bateu { color: var(--bad); font-weight: 800; background: #FBE1DF; }
.tabela-departamentos tr.total td { background: var(--surface-2); font-weight: 800; }

/* Campanha Excelência: slides da campanha em tela cheia, resultado por equipe e desafios entre supervisores */
.slide.imagem-cheia { padding: 0; background: #fff; }
.slide.imagem-cheia img { width: 100%; height: 100%; object-fit: contain; }
.exc-sub { margin: -12px 0 18px; font-size: clamp(13px, 1.3vw, 18px); font-weight: 700; color: var(--ink-soft); }
.exc-sub b { color: var(--accent); }
.tabela-excelencia { width: 100%; max-width: 960px; border-collapse: collapse; font-size: clamp(13px, 1.25vw, 18px); }
.tabela-excelencia th, .tabela-excelencia td { border: 1px solid var(--border); padding: 7px 12px; text-align: center; }
.tabela-excelencia thead th { background: var(--accent); color: #fff; font-weight: 800; text-transform: uppercase; }
.tabela-excelencia td.nome-col { text-align: left; font-weight: 800; }
.tabela-excelencia td.pts { font-weight: 800; color: var(--accent); }
.tabela-excelencia td.pouco { color: var(--bad); font-weight: 800; }
.tabela-excelencia tr.lider td { background: var(--creme); }
.tabela-excelencia tr.total td { background: var(--surface-2); font-weight: 800; }
.exc-duelos { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; width: 100%; max-width: 1240px; }
.exc-duelo { background: #fff; border: 1px solid var(--border); border-radius: 16px; padding: 14px 12px 12px; box-shadow: 0 8px 24px -14px rgba(0,0,0,.35); }
.exc-duelo h3 { margin: 0 0 10px; font-size: 14px; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-soft); }
.exc-lados { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 6px; }
.exc-lado { border-radius: 12px; padding: 10px 6px; }
.exc-lado.venceu { background: var(--creme); box-shadow: 0 0 0 2px var(--gold) inset; }
.exc-lado img, .exc-lado .ini { width: clamp(64px, 7vw, 96px); height: clamp(64px, 7vw, 96px); border-radius: 50%; object-fit: cover; display: inline-grid; place-items: center; }
.exc-lado .ini { background: var(--surface-2); font-weight: 800; font-size: 24px; color: var(--ink-soft); }
.exc-lado .nome { font-weight: 800; font-size: clamp(15px, 1.5vw, 20px); margin-top: 6px; text-transform: uppercase; }
.exc-lado .pts { font-weight: 800; font-size: clamp(20px, 2.2vw, 30px); color: var(--accent); font-variant-numeric: tabular-nums; }
.exc-lado .lbl { font-size: 11px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-faint); }
.exc-lado .vence { display: inline-block; margin-top: 6px; font-size: 12px; font-weight: 800; color: var(--good); text-transform: uppercase; }
.exc-vs { font-family: "Roboto Slab", Georgia, serif; font-weight: 800; color: var(--accent); font-size: clamp(18px, 2vw, 26px); }
.exc-dif { margin-top: 10px; font-weight: 700; color: var(--ink-soft); font-size: clamp(12px, 1.1vw, 15px); }
@media (max-width: 900px) { .exc-duelos { grid-template-columns: 1fr; } }

/* Divisor "Vendedor Destaque" — painel dividido: texto à esquerda, e à
   direita uma composição (círculo dourado + troféu) no lugar da foto de
   banco de imagens datada do PowerPoint original. */
.slide.destaque-capa { padding: 0; }
.destaque-capa-inner {
  position: relative; overflow: hidden; width: 100%; height: 100%;
  display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; text-align: left;
}
.destaque-capa-arte {
  position: absolute; inset: 0; background: var(--accent);
  clip-path: polygon(40% 0, 100% 0, 100% 100%, 26% 100%);
  display: flex; align-items: center; justify-content: center;
}
.destaque-capa-circulo {
  position: absolute; width: 56%; aspect-ratio: 1; border-radius: 50%; background: var(--gold);
  right: 6%; top: 50%; transform: translateY(-50%);
}
.destaque-capa-foto { position: relative; z-index: 2; height: 92%; max-height: 640px; width: auto; object-fit: contain; }
.destaque-capa-texto { position: relative; z-index: 2; max-width: 50%; padding: 64px 4vw 40px 6vw; }
.destaque-capa-texto h1 { font-size: clamp(26px, 3.6vw, 46px); font-weight: 800; text-transform: uppercase; margin: 0 0 8px; color: var(--ink); line-height: 1.1; }
.destaque-capa-texto .subtitulo { font-size: clamp(14px, 1.8vw, 21px); font-weight: 800; text-transform: uppercase; margin: 0 0 30px; color: var(--ink); }
.destaque-capa-lista { list-style: none; padding: 0; margin: 0 0 40px; display: flex; flex-direction: column; gap: 18px; }
.destaque-capa-lista li { font-size: clamp(14px, 1.6vw, 20px); font-weight: 800; color: var(--ink); }
.destaque-capa-lista li::before { content: "✦ "; color: var(--accent); }
.destaque-capa-texto .logo-friato-rodape img { height: 50px; width: auto; }

/* Prêmio (Jantar Exclusivo etc.) — título preto itálico com sombra tipo
   "gravado", logos Friato nos dois cantos, logo do prêmio centralizada. */
.slide.premio-capa { justify-content: flex-start; padding-top: 30px; }
.premio-capa .logo-topo { position: absolute; top: 20px; }
.premio-capa .logo-topo.esq { left: 26px; }
.premio-capa .logo-topo.dir { right: 26px; }
.premio-capa .logo-topo img { height: 120px; width: auto; }
.premio-titulo {
  font-weight: 800; font-style: italic; text-transform: uppercase; color: #1A1A1A;
  font-size: clamp(24px, 3.4vw, 40px); text-align: center; line-height: 1.2; margin: 8px 0 40px;
  text-shadow: 2px 3px 3px rgba(26,26,26,0.35);
}
.premio-logo { max-width: 380px; width: 44%; height: auto; filter: drop-shadow(0 10px 20px rgba(26,26,26,0.15)); }
.premio-trofeu { height: min(46vh, 380px); width: auto; filter: drop-shadow(0 12px 22px rgba(26,26,26,0.25)); }
.premio-trofeu-legenda {
  margin-top: 26px; padding: 10px 34px; border-radius: 999px; background: #1A1A1A; color: #F3C500;
  font-weight: 800; text-transform: uppercase; letter-spacing: 1px; font-size: clamp(16px, 2vw, 24px);
}

/* Grade 2x2 do prêmio (ambiente do restaurante): fotos reais extraídas do
   PowerPoint, logos nos quadrantes brancos. O quadrante do buffet corta a
   faixa de marca d'água do rodapé da foto original. */
.slide.premio-grade { padding: 0; }
.premio-grid { width: 100%; height: 100%; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; }
.premio-grid .quadro { display: flex; align-items: center; justify-content: center; overflow: hidden; background: #fff; position: relative; }
.premio-grid .quadro img.foto { width: 100%; height: 100%; object-fit: cover; }
.premio-grid .quadro.buffet img.foto { object-position: 50% 8%; transform: scale(1.1); }
.premio-grid .quadro img.marca { max-width: 62%; max-height: 55%; object-fit: contain; }

/* Sequência "Resultado / Vendedor Destaque" — cabeçalho com logo T&T à
   esquerda e Friato à direita, título preto, e uma onda vermelha cobrindo
   a parte de baixo do slide (réplica do PowerPoint). */
.slide.resultado-onda-slide { padding: 0; }
.resultado-onda-inner {
  position: relative; overflow: hidden; width: 100%; height: 100%;
  display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
}
.resultado-onda { position: absolute; left: -20%; width: 140%; top: 27vh; height: 100vh; border-radius: 50%; background: var(--accent); }
.resultado-cabecalho { position: relative; z-index: 2; width: 100%; display: flex; align-items: center; justify-content: center; padding: 14px 6vw 0; flex: 0 0 auto; }
.resultado-cabecalho .logo-tt { position: absolute; left: 22px; top: 10px; height: 130px; width: auto; }
.resultado-cabecalho .logo-friato { position: absolute; right: 22px; top: 10px; height: 120px; width: auto; }
.resultado-cabecalho h1 { color: #1A1A1A; font-weight: 800; text-transform: uppercase; font-size: clamp(28px, 3.6vw, 44px); margin: 0; }
.resultado-subtitulo {
  position: relative; z-index: 2; text-align: center; font-family: "Roboto Slab", Georgia, serif;
  font-style: italic; font-weight: 800; color: var(--accent); text-decoration: underline;
  text-decoration-color: var(--accent); font-size: clamp(22px, 3.2vw, 36px); margin: 8px 0 20px;
}
.resultado-corpo { position: relative; z-index: 2; width: 100%; display: flex; align-items: center; justify-content: center; gap: 34px; flex-wrap: wrap; padding: 0 5vw; margin-top: 10px; }
.tabela-resultado { border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; font-size: clamp(16px, 1.7vw, 22px); box-shadow: 0 10px 26px rgba(0,0,0,0.25); }
.tabela-resultado th { background: #111; color: #fff; padding: 14px 26px; text-transform: uppercase; font-weight: 800; }
.tabela-resultado td { padding: 13px 26px; text-align: center; border: 1px solid #ddd; font-weight: 700; }
.tabela-resultado td.pct { background: #A9E8B4; font-weight: 800; }
.tabela-resultado tr.media td { background: var(--good); color: #fff; font-weight: 800; }
.tabela-resultado tr.media td.pct { background: #111; color: #fff; }
.resultado-vazio {
  position: relative; z-index: 2; background: #fff; border-radius: 16px; padding: 30px 44px;
  font-weight: 800; text-transform: uppercase; color: var(--ink-soft); text-align: center;
  font-size: clamp(16px, 2vw, 22px); box-shadow: 0 10px 26px rgba(0,0,0,0.2);
}
.badge-vendedor { display: flex; flex-direction: column; align-items: center; gap: 12px; }
.badge-vendedor .anel {
  width: 190px; height: 190px; border-radius: 50%; background: var(--gold);
  display: flex; align-items: center; justify-content: center; box-shadow: 0 10px 26px rgba(0,0,0,0.25); position: relative;
}
.badge-vendedor .anel img.foto-vendedor { width: 76%; height: 76%; border-radius: 50%; object-fit: cover; border: 4px solid #fff; }
.badge-vendedor .anel .foto-fallback {
  width: 76%; height: 76%; border-radius: 50%; border: 4px solid #fff; background: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 44px; font-weight: 800; color: var(--ink-soft);
}
.badge-vendedor .anel .logo-mini { position: absolute; top: 4px; left: 4px; height: 30px; width: auto; background: #fff; border-radius: 50%; padding: 3px; }
.badge-vendedor .legenda {
  background: #fff; border-radius: 999px; padding: 6px 18px; font-weight: 800; font-size: 12px;
  text-transform: uppercase; color: var(--ink); box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
.estrategia-alvo { position: relative; width: 220px; height: 220px; display: flex; align-items: center; justify-content: center; }
.estrategia-alvo .anel-alvo { position: absolute; border-radius: 50%; border: 10px solid rgba(255,255,255,0.9); }
.estrategia-alvo .anel-1 { width: 220px; height: 220px; }
.estrategia-alvo .anel-2 { width: 150px; height: 150px; border-color: rgba(255,255,255,0.7); }
.estrategia-alvo .anel-3 { width: 80px; height: 80px; background: #fff; border: none; }
.estrategia-alvo .dardo { position: absolute; width: 90px; top: 50%; left: 50%; transform: translate(-20%, -50%) rotate(-8deg); filter: drop-shadow(0 4px 8px rgba(0,0,0,0.4)); }
.resultado-banner {
  position: relative; z-index: 2; width: 100%; text-align: center; color: #fff; font-weight: 800;
  text-transform: uppercase; font-size: clamp(18px, 2.6vw, 30px); padding: 18px 0 30px;
}

/* Positivação Dia 15 e Dia 30 — slide de regras (texto fixo, sem dados
   variáveis): título verde, logos T&T nos cantos, 3 linhas com ícone +
   explicação, igual ao original. */
.regras-titulo { color: var(--good); font-weight: 800; text-transform: uppercase; font-size: clamp(20px, 2.8vw, 34px); margin: 0 0 26px; }
.regras-lista { width: 100%; max-width: 880px; display: flex; flex-direction: column; gap: 16px; }
.regra-linha { display: flex; align-items: center; gap: 20px; background: var(--surface-2); border-radius: 14px; padding: 16px 28px; }
.regra-linha .icone {
  width: 54px; height: 54px; border: 2px solid var(--border); border-radius: 10px; background: #fff;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.regra-linha .icone svg { width: 30px; height: 30px; stroke: #2E5F7A; fill: none; }
.regra-linha .texto { font-weight: 800; font-size: clamp(14px, 1.7vw, 20px); text-align: left; color: var(--ink); }

/* Destaque (vendedor/supervisor) */
.destaque-card {
  display: flex; flex-direction: column; align-items: center; gap: 18px;
}
.destaque-foto {
  width: 168px; height: 168px; border-radius: 50%; border: 4px solid var(--gold);
  object-fit: cover; box-shadow: 0 0 0 8px rgba(231,178,59,0.12);
}
.destaque-foto-fallback {
  width: 168px; height: 168px; border-radius: 50%; border: 4px solid var(--gold);
  box-shadow: 0 0 0 8px rgba(231,178,59,0.12);
  display: flex; align-items: center; justify-content: center;
  font-size: 56px; font-weight: 800; background: var(--surface-2); color: var(--ink-soft);
}
.destaque-nome { font-size: clamp(30px, 4.4vw, 50px); font-weight: 800; }
.destaque-sub { color: var(--ink-soft); font-size: 16px; margin-top: -8px; }
.destaque-motivo {
  max-width: 640px; font-size: 18px; color: var(--ink-soft); line-height: 1.5;
  background: var(--creme); border: 1px solid var(--gold); border-radius: 16px; padding: 20px 26px; margin-top: 10px;
  box-shadow: 0 2px 10px rgba(26,26,26,0.06);
}
.trofeu { font-size: 44px; margin-bottom: -6px; }

/* Campanha Agosto — flyer de premiação por caixas vendidas. Sem foto real
   disponível pro par de vendedores comemorando (não veio no PowerPoint
   original), então a "cena" é substituída por uma medalha/cifrão em CSS,
   igual ao tratamento já usado em Novos Colaboradores. */
.slide.campanha-agosto { padding: 0; background: #5c0f10; }
.campanha-agosto-inner {
  position: relative; overflow: hidden; width: 100%; height: 100%;
  background:
    repeating-linear-gradient(90deg, rgba(0,0,0,0.16) 0 18px, rgba(255,255,255,0.03) 18px 36px),
    radial-gradient(120% 90% at 50% 0%, #8a1a1a 0%, #5c0f10 60%, #3d0a0a 100%);
  display: flex; align-items: center; justify-content: center;
  padding: 0 5vw; text-align: left;
}
.campanha-faixa {
  position: absolute; top: 34px; right: -68px; width: 360px; padding: 10px 0;
  background: linear-gradient(180deg, #F3C500, #C69200); color: #3d0a0a;
  font-weight: 900; text-transform: uppercase; text-align: center; font-size: 15px;
  letter-spacing: 0.03em; transform: rotate(28deg); box-shadow: 0 6px 14px rgba(0,0,0,0.35);
}
.campanha-direita { flex: 0 0 auto; max-width: 640px; }
.campanha-titulo {
  color: var(--gold); font-weight: 900; text-transform: uppercase; letter-spacing: 0.02em;
  font-size: clamp(36px, 5.4vw, 64px); margin: 0 0 18px; text-shadow: 0 4px 10px rgba(0,0,0,0.4);
}
.tabela-campanha {
  border-collapse: collapse; background: rgba(0,0,0,0.55); border: 2px solid var(--gold);
  border-radius: 14px; overflow: hidden; width: 100%; box-shadow: 0 14px 30px rgba(0,0,0,0.4);
}
.tabela-campanha td {
  padding: 12px 30px; font-size: clamp(17px, 2vw, 24px); font-weight: 800; color: #fff;
  border-bottom: 1px solid rgba(243,197,0,0.25);
}
.tabela-campanha tr:last-child td { border-bottom: none; }
.tabela-campanha td:first-child { color: var(--gold); }
.tabela-campanha td:last-child { text-align: right; }
.campanha-produto {
  display: flex; align-items: center; gap: 14px; margin-top: 22px;
  background: #fff; border-radius: 14px; padding: 10px 20px; width: 100%; box-sizing: border-box;
  box-shadow: 0 8px 20px rgba(0,0,0,0.35);
}
.campanha-produto .logo-box { width: 56px; height: 40px; flex: none; display: flex; align-items: center; justify-content: center; }
.campanha-produto .logo-box img { max-width: 100%; max-height: 100%; object-fit: contain; }
.campanha-produto span { font-weight: 800; color: var(--accent); font-size: 15px; text-transform: uppercase; }
.campanha-selo {
  position: absolute; bottom: 30px; right: 5vw; width: 70px; height: 70px; border-radius: 50%;
  background: linear-gradient(180deg, #FFE998, #B88900); display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 34px; box-shadow: 0 8px 20px rgba(0,0,0,0.4);
}

/* Ganhadores da Campanha (Hambúrguer) — fundo preto com o RCA vencedor de
   cada faixa em volta de um cartão central de premiação, réplica livre do
   estilo "GANHADORES" que o Edmar já usa nos prints de fechamento. */
.slide.ganhadores-campanha { padding: 0; background: #000; }
.ganhadores-campanha-inner {
  position: relative; width: 100%; height: 100%; display: flex; flex-direction: column;
  align-items: center; padding: 26px 4vw 20px;
}
.ganhadores-titulo {
  color: #fff; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
  font-size: clamp(26px, 3.6vw, 44px); margin: 0 0 6px;
}
.ganhadores-linha { width: 88%; max-width: 900px; border-top: 1px dashed rgba(255,255,255,0.35); margin-bottom: 18px; }
.ganhadores-corpo { flex: 1; width: 100%; display: flex; align-items: center; justify-content: center; gap: 3vw; }
.ganhadores-col { display: flex; flex-direction: column; gap: 18px; align-items: center; }
.ganhadores-logo-topo { position: absolute; top: 10px; z-index: 3; }
.ganhadores-logo-topo.esq { left: 2vw; }
.ganhadores-logo-topo.dir { right: 2vw; }
.ganhadores-logo-topo img { height: 130px; width: auto; max-width: 22vw; object-fit: contain; filter: drop-shadow(0 6px 14px rgba(0,0,0,0.5)); }
.ganhadores-premio {
  flex: 0 0 auto; background: linear-gradient(180deg, #7a0f0f, #4a0808); border: 2px solid var(--gold);
  border-radius: 18px; padding: 22px 34px; text-align: center; box-shadow: 0 16px 34px rgba(0,0,0,0.6);
  position: relative;
}
.ganhadores-premio .nivel {
  display: inline-block; background: linear-gradient(180deg, #F3C500, #C69200); color: #3d0a0a;
  font-weight: 900; text-transform: uppercase; font-size: 13px; letter-spacing: 0.04em;
  padding: 5px 16px; border-radius: 999px; margin-bottom: 12px;
}
.ganhadores-premio .titulo { color: #fff; font-weight: 800; text-transform: uppercase; font-size: 20px; letter-spacing: 0.03em; }
.ganhadores-premio .caixas { color: var(--gold); font-weight: 900; font-size: clamp(20px, 2.4vw, 28px); margin: 4px 0 14px; }
.ganhadores-premio .valor {
  background: rgba(0,0,0,0.55); border-radius: 10px; padding: 10px 20px; color: #fff;
  font-weight: 900; font-size: clamp(26px, 3.2vw, 38px);
}
.ganhador-badge { display: flex; flex-direction: column; align-items: center; gap: 10px; width: 168px; }
.ganhador-badge .gb-quadro {
  width: 148px; height: 148px; background: var(--gold); border-radius: 18px;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 10px 22px rgba(0,0,0,0.5);
}
.ganhador-badge .gb-anel {
  width: 120px; height: 120px; border-radius: 50%; border: 4px solid #fff; overflow: hidden;
  background: #fff; display: flex; align-items: center; justify-content: center;
}
.ganhador-badge .gb-anel img { width: 100%; height: 100%; object-fit: cover; }
.ganhador-badge .gb-anel .gb-fallback { font-weight: 800; color: var(--ink-soft); font-size: 32px; }
.ganhador-badge .gb-nome {
  background: #fff; border-radius: 999px; padding: 6px 14px; font-weight: 800; font-size: 13px;
  text-transform: uppercase; color: var(--ink); text-align: center; line-height: 1.25;
}
.ganhadores-sem {
  color: rgba(255,255,255,0.7); font-weight: 800; text-transform: uppercase; font-size: 18px;
  text-align: center;
}
.ganhadores-pagina { position: absolute; bottom: 18px; right: 24px; color: rgba(255,255,255,0.45); font-size: 12px; font-weight: 700; }

/* Navegação */
.nav-dots { position: fixed; bottom: 26px; left: 50%; transform: translateX(-50%); display: flex; gap: 8px; z-index: 20; }
.nav-dots .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--border); cursor: pointer; transition: background 0.2s, transform 0.2s; }
.nav-dots .dot.active { background: var(--accent); transform: scale(1.3); }
.nav-arrow {
  position: fixed; top: 50%; transform: translateY(-50%); z-index: 20;
  width: 44px; height: 44px; border-radius: 50%; border: 1px solid var(--border);
  background: var(--surface); color: var(--ink-soft); display: flex; align-items: center; justify-content: center;
  cursor: pointer; font-size: 20px; box-shadow: 0 2px 10px rgba(26,26,26,0.08);
}
.nav-arrow:hover { color: var(--ink); border-color: var(--accent); }
.nav-arrow.prev { left: 20px; }
.nav-arrow.next { right: 20px; }
.slide-counter { position: fixed; top: 20px; right: 24px; color: var(--ink-faint); font-size: 13px; font-weight: 700; z-index: 20; }

@media (max-width: 700px) {
  .nav-arrow { display: none; }
}

/* Proposta Digital — treinamento que o supervisor apresenta à equipe:
   print do celular à esquerda (moldura de aparelho) e o passo a passo à direita. */
.slide.pd { justify-content: center; padding: 150px 5vw 44px; }
.pd-grade { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: clamp(28px, 4.5vw, 72px); align-items: center; width: 100%; max-width: 1240px; text-align: left; }
.pd-duas { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; align-items: start; }
.pd-duas .pd-whats { margin-bottom: 0; }
.pd-fone { height: min(calc(100vh - 210px), 640px); aspect-ratio: 585 / 1266; border-radius: 34px; border: 10px solid #1A1A1A; overflow: hidden; background: #FFFFFF; box-shadow: 0 18px 40px rgba(26,26,26,0.28); }
.pd-fone img { width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; }
.pd-passo { display: inline-block; background: var(--accent); color: #FFFFFF; font-weight: 900; border-radius: 999px; padding: 6px 18px; font-size: clamp(13px, 1.3vw, 17px); letter-spacing: 0.08em; text-transform: uppercase; }
.slide.pd h1 { color: var(--accent); font-size: clamp(28px, 3.5vw, 48px); line-height: 1.1; margin: 12px 0 22px; text-align: left; }
.pd-sub { font-size: clamp(16px, 1.8vw, 23px); font-weight: 700; color: var(--ink-soft); margin: -10px 0 22px; }
.pd-lista { display: flex; flex-direction: column; gap: 12px; }
.pd-item { display: flex; gap: 16px; align-items: flex-start; background: var(--surface-2); border-radius: 14px; padding: 14px 20px; }
.pd-item .n { flex: none; width: 38px; height: 38px; border-radius: 50%; background: var(--good); color: #FFFFFF; font-weight: 900; font-size: 19px; display: grid; place-items: center; }
.pd-item .t { font-size: clamp(15px, 1.6vw, 21px); font-weight: 800; color: var(--ink); line-height: 1.3; }
.pd-item .t b { color: var(--accent); }
.pd-item .t small { display: block; font-weight: 500; color: var(--ink-soft); font-size: 0.82em; margin-top: 3px; }
.pd-whats { background: #DCF8C6; border-radius: 16px 16px 4px 16px; padding: 14px 20px; font-size: clamp(13px, 1.25vw, 16px); line-height: 1.4; color: #1A1A1A; white-space: pre-line; box-shadow: 0 6px 16px rgba(26,26,26,0.14); margin-bottom: 16px; max-width: 560px; }
.pd-acomp { grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); }
.pd-tela { height: min(calc(100vh - 210px), 680px); border: 8px solid #1A1A1A; border-radius: 16px; overflow: hidden; background: #F4F1EC; box-shadow: 0 18px 40px rgba(26,26,26,0.28); position: relative; }
.pd-tela::before { content: "Carregando o painel ao vivo… (precisa de internet)"; position: absolute; inset: 0; display: grid; place-items: center; color: var(--ink-faint); font-weight: 700; font-size: 15px; }
.pd-tela iframe { position: relative; width: 100%; height: 100%; border: 0; display: block; background: transparent; }
.pd-abrir { display: inline-block; margin-top: 16px; color: var(--accent); font-weight: 800; font-size: clamp(14px, 1.4vw, 18px); text-decoration: none; border-bottom: 2px solid currentColor; }
.pd-whats-rotulo { font-size: 13px; font-weight: 800; color: var(--ink-faint); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 6px; }
@media (max-width: 800px) {
  .slide.pd { overflow-y: auto; justify-content: flex-start; padding-top: 110px; }
  .pd-grade, .pd-duas { grid-template-columns: 1fr; }
  .pd-fone { height: 52vh; margin: 0 auto; }
}
</style>
</head>
<body>

<div class="slides" id="slides"></div>
<button class="nav-arrow prev" id="btnPrev">&larr;</button>
<button class="nav-arrow next" id="btnNext">&rarr;</button>
<div class="nav-dots" id="dots"></div>
<div class="slide-counter" id="counter"></div>
<button class="voltar-completo" id="btnVoltarCompleto">&larr; Painel completo</button>

<script>
const DADOS = __DADOS_JSON__;
const FOTOS_SUPERVISORES = __FOTOS_SUPERVISORES_JSON__;
const FOTOS_RCAS_BASE = __FOTOS_RCAS_JSON__;
// 01/12/2026: no fechamento pelo portal os nomes vêm inteiros ("MARCEL HENRIQUE", "FERNANDO O.", "EDGARD") e as
// fotos têm o nome da SOMA ("MARCEL HENRIQU", "FERNANDO OLIVE", "EDGARD MARLON"). Sem a foto exata, procura pelo
// começo do nome (sem ponto, nos dois sentidos), só com 6+ letras e só se achar UMA foto ("LUCAS" não pega ninguém).
const FOTOS_RCAS = new Proxy(FOTOS_RCAS_BASE, { get(t, k) {
  if (typeof k !== "string" || k in t) return t[k];
  const n = s => s.replace(/\./g, "").replace(/\s+/g, " ").trim();
  const alvo = n(k);
  const achou = Object.keys(t).filter(c => {
    const cc = n(c), curto = cc.length < alvo.length ? cc : alvo;
    return curto.length >= 6 && (cc.startsWith(alvo) || alvo.startsWith(cc));
  });
  return achou.length === 1 ? t[achou[0]] : undefined;
} });
const EMBLEMAS = __EMBLEMAS_JSON__;
const EXCELENCIA_SLIDES = __EXCELENCIA_SLIDES_JSON__;
const LOGISTICA_SLIDES = __LOGISTICA_SLIDES_JSON__;  // devoluções GYN do mês fechado (bloco Logística da pauta)
function slideLogisticaImagem(uri) {
  return `<div class="slide imagem-cheia"><img src="${uri}" alt="Logística: devoluções da equipe GYN"></div>`;
}
const PROPOSTA_DIGITAL_IMGS = __PROPOSTA_DIGITAL_JSON__;

function normalizarNomeFoto(nome) {
  return (nome || "").replace(/\s*-\s*$/, "").trim().toUpperCase();
}
function fmtPct(v) { return (v * 100).toLocaleString("pt-BR", { maximumFractionDigits: 0 }) + "%"; }
function fmtNum1(v) { return v.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 }); }
function iniciais(nome) {
  return (nome || "").split(/\s+/).filter(Boolean).slice(0, 2).map(p => p[0]).join("").toUpperCase();
}

function slideCapa() {
  const partesMes = (DADOS.mes || "").split(" ");
  const mesNome = (partesMes[0] || "").toUpperCase();
  const ano = partesMes[1] || "";
  return `
    <div class="slide capa active">
      <h1 class="capa-titulo">
        <span class="capa-linha">REUNIÃO DE FECHAMENTO</span>
        <span class="capa-linha">${mesNome}</span>
        <span class="capa-linha ano">${ano}</span>
      </h1>
      <div class="logo-anel"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
    </div>`;
}

function slideEncerramento() {
  return `
    <div class="slide encerramento">
      <img class="logo-tt" src="__LOGO_URI__" alt="T&amp;T Alimentos">
      <h1 class="obrigado">Obrigado !</h1>
      <h1 class="boas-venda">Boas Venda !</h1>
    </div>`;
}

function slideCronograma() {
  const pauta = [
    // 01/12/2026: reunião passou para 08:00 às 09:30 (90 min) — tempos de 05/11 aumentados na mesma proporção (×1,5)
    // 03/12/2026: o Edmar mudou para sexta 04/12, das 17:00 às 18:00 (60 min, "preciso finalizar às 18:00") —
    // tempos de 90 min reduzidos na mesma proporção (×2/3), arredondados para somar 60
    // (01/12: Proposta Digital saiu; o tempo dela foi para Excelência e Vendedor/Supervisor Destaque)
    ["INICIO REUNIÃO", "SUPERVISORES", "VERBAL", "03 MINUTOS - 17:03 HS"],
    ["APRESENTAÇÃO RESULTADOS ANUAL", "SUPERVISORES", "PROJEÇÃO", "05 MINUTOS - 17:08 HS"],
    ["APRESENTAÇÃO RESULTADOS MENSAL", "SUPERVISORES", "PROJEÇÃO", "15 MINUTOS - 17:23 HS"],
    ["PREMIAÇÃO THERMO", "SUPERVISORES", "PROJEÇÃO", "03 MINUTOS - 17:26 HS"],
    ["PREMIAÇÃO INDUSTRIALIZADO", "SUPERVISORES", "PROJEÇÃO", "03 MINUTOS - 17:29 HS"],
    ["POSITIVAÇÃO DIA 15 E DIA 30", "SUPERVISORES", "PROJEÇÃO", "03 MINUTOS - 17:32 HS"],
    ["RESULTADO RECOMPRA", "SUPERVISORES", "PROJEÇÃO", "03 MINUTOS - 17:35 HS"],
    ["VENDA DE DEPARTAMENTOS", "SUPERVISORES", "PROJEÇÃO", "04 MINUTOS - 17:39 HS"],
    ["LOGISTICA", "SUPERVISORES", "PROJEÇÃO", "04 MINUTOS - 17:43 HS"],
    ["PREMIAÇÃO EXCELÊNCIA (CAMPANHA E RESULTADOS)", "SUPERVISORES", "PROJEÇÃO", "08 MINUTOS - 17:51 HS"],
    ["VENDEDOR DESTAQUE", "SUPERVISORES", "PROJEÇÃO", "04 MINUTOS - 17:55 HS"],
    ["SUPERVISOR DESTAQUE", "SUPERVISORES", "PROJEÇÃO", "04 MINUTOS - 17:59 HS"],
    ["ENCERRAMENTO", "SUPERVISORES", "PROJEÇÃO", "01 MINUTO - 18:00 HS"],
  ].map(([oque, quem, como, tempo]) => `
    <tr><td>${oque}</td><td>${quem}</td><td>${como}</td><td>${tempo}</td><td></td></tr>`).join("");
  return `
    <div class="slide divisor">
      <div class="divisor-faixa"><h1>Cronograma da Reunião</h1></div>
      <div class="cronograma-conteudo">
        <div class="cronograma-topo">
          <img src="__LOGO_URI__" alt="T&amp;T Alimentos">
          <h2>T &amp; T GOIÂNIA</h2>
          <img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos">
        </div>
        <div class="cronograma-linha2">
          <div class="data">DATA: ${DADOS.data_reuniao || "A DEFINIR"}</div>
          <div class="horario">HORÁRIO: (17:00 AS 18:00 HS)</div>
        </div>
        <div class="cronograma-linha3">
          <div class="meet">ONLINE · GOOGLE MEET</div>
          <div class="coord">COORDENADOR: <span>SUPERVISORES</span></div>
        </div>
        <div class="cronograma-linha4">DIRETORIA:</div>
        <div class="cronograma-linha5">CONVIDADOS: TODOS OS VENDEDORES E SUPERVISORES</div>
        <table class="tabela-cronograma">
          <thead><tr><th>O QUÊ</th><th>QUEM</th><th>COMO</th><th>TEMPO</th><th>OBSERVAÇÕES</th></tr></thead>
          <tbody>${pauta}</tbody>
        </table>
      </div>
    </div>`;
}

function slideNovosColaboradores() {
  return `
    <div class="slide">
      <div class="titulo-com-linha">
        <h1>Novos Colaboradores</h1>
        <div class="linha"></div>
      </div>
      <div class="novos-colab-img">
        <div class="peca"></div><div class="peca"></div><div class="peca"></div><div class="peca"></div>
      </div>
    </div>`;
}

function fmtMoeda(v) {
  return "R$ " + Math.abs(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}
function celMoeda(v) {
  if (v === null || v === undefined) return `<td></td>`;
  const neg = v < 0;
  return `<td class="${neg ? "neg" : ""}">${neg ? "(" + fmtMoeda(v) + ")" : fmtMoeda(v)}</td>`;
}
function celPct(v) {
  if (v === null || v === undefined) return `<td></td>`;
  const txt = (v * 100).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "%";
  return `<td class="${v < 0 ? "neg" : ""}">${txt}</td>`;
}
function celNum(v) {
  if (v === null || v === undefined) return `<td></td>`;
  return `<td class="${v < 0 ? "neg" : ""}">${v.toLocaleString("pt-BR")}</td>`;
}
function celPreco(v) {
  if (v === null || v === undefined) return `<td></td>`;
  return `<td>R$ ${v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>`;
}
function logosEvolucao(uriEsq, uriDir) {
  uriEsq = uriEsq || "__LOGO_URI__";
  uriDir = uriDir || "__LOGO_URI__";
  return `
    <div class="evolucao-logo esq"><img src="${uriEsq}" alt="T&amp;T Alimentos"></div>
    <div class="evolucao-logo dir"><img src="${uriDir}" alt="T&amp;T Alimentos"></div>`;
}

function slideEvolucaoFaturamento() {
  const linhas = DADOS.evolucao_faturamento || [];
  const total = DADOS.evolucao_total_faturamento || {};
  if (!linhas.length) return "";
  const rows = linhas.map(m => `
    <tr>
      <td class="mes">${m.mes.toUpperCase()}</td>
      ${celMoeda(m.meta)}
      ${celMoeda(m.faturamento)}
      ${celPct(m.pct_meta)}
      ${celMoeda(m.saldo_meta)}
    </tr>`).join("");
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="evolucao-titulo">Evolução Anual GYN</h1>
      <table class="tabela-evolucao">
        <caption>Faturamento 2026</caption>
        <thead><tr><th>Mês</th><th>Meta 2025</th><th>Faturamento</th><th>% Meta</th><th>Saldo Meta</th></tr></thead>
        <tbody>
          ${rows}
          <tr class="total">
            <td class="mes">TOTAL</td>
            ${celMoeda(total.meta)}
            ${celMoeda(total.faturamento)}
            ${celPct(total.pct_meta)}
            ${celMoeda(total.saldo_meta)}
          </tr>
        </tbody>
      </table>
    </div>`;
}

function slideEvolucaoOperacional() {
  const linhas = DADOS.evolucao_operacional || [];
  const total = DADOS.evolucao_total_operacional || {};
  if (!linhas.length) return "";
  const rows = linhas.map(m => `
    <tr>
      <td class="mes">${m.mes.toUpperCase()}</td>
      ${celPct(m.margem_pct)}
      ${celNum(m.peso)}
      ${celPreco(m.preco_medio)}
      ${celPct(m.variacao_pct)}
      ${celNum(m.cli_atendidos)}
      ${celNum(m.cresc_mensal)}
    </tr>`).join("");
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="evolucao-titulo">Evolução Anual GYN</h1>
      <table class="tabela-evolucao">
        <thead><tr><th>Mês</th><th>Margem</th><th>Peso</th><th>Preço Médio</th><th>Variação</th><th>Cli. Atendidos</th><th>Cresc. Mensal</th></tr></thead>
        <tbody>
          ${rows}
          <tr class="total">
            <td class="mes">TOTAL</td>
            ${celPct(total.margem_pct)}
            ${celNum(total.peso)}
            ${celPreco(total.preco_medio)}
            ${celPct(total.variacao_pct)}
            ${celNum(total.cli_atendidos)}
            ${celNum(total.cresc_mensal)}
          </tr>
        </tbody>
      </table>
    </div>`;
}

/* 01/12/2026: quadro "GV EDMAR GOIÂNIA" do Edmar (Performance x Meta x Realizado), com o resultado GV do mês
   (todas as equipes + Telemarketing) — DADOS.gv vem do config_mes.json, conferido com a tabela dele. */
function slideGvResumo() {
  const gv = DADOS.gv;
  if (!gv) return "";
  const mesNome = (DADOS.mes || "").split(" ")[0].toUpperCase();
  const brl = v => "R$ " + v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const num = (v, c) => v.toLocaleString("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });
  const linha = (nome, meta, real, pct) => `
    <tr><td class="mes">${nome}</td><td>${meta}</td><td>${real}</td>
      <td class="${pct >= 1 ? "pos" : "neg"}" style="font-weight:800;color:var(--${pct >= 1 ? "good" : "bad"})">${num(pct * 100, 2)}%</td></tr>`;
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="evolucao-titulo">GV Edmar Goiânia · ${mesNome}</h1>
      <table class="tabela-evolucao" style="font-size:clamp(16px,2.1vw,28px);margin-top:30px">
        <colgroup><col style="width:28%"><col style="width:27%"><col style="width:27%"><col style="width:18%"></colgroup>
        <thead><tr><th>Performance</th><th>Meta</th><th>Realizado</th><th>%</th></tr></thead>
        <tbody>
          ${linha("MIX", num(gv.meta_mix, 2), num(gv.mix, 2), gv.mix / gv.meta_mix)}
          ${linha("MARGEM", num(gv.meta_margem * 100, 2) + "%", num(gv.margem * 100, 2) + "%", gv.margem / gv.meta_margem)}
          ${linha("FATURAMENTO", brl(gv.meta_financeiro), brl(gv.faturamento), gv.faturamento / gv.meta_financeiro)}
          ${linha("POSITIVAÇÃO", num(gv.meta_positivacao, 0), num(gv.positivacao, 0), gv.positivacao / gv.meta_positivacao)}
        </tbody>
      </table>
    </div>`;
}

function slideResultado4PilaresCapa() {
  const emblemasHtml = SUPERVISORES.map(sup => `
    <button type="button" class="emblema emblema-clicavel" data-sup="${sup.chave}" title="Ver só a equipe ${sup.nome}">
      <img src="${EMBLEMAS[sup.emblema]}" alt="${sup.nome}">
    </button>`).join("");
  return `
    <div class="slide pilares-capa">
      <div class="logo-topo esq"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      <div class="logo-topo dir"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      <div class="pilares-capa-meio">
        <div class="subtitulo">Resultado 4 Pilares</div>
        <div class="titulo-time">TIME T&amp;T<br>GYN</div>
      </div>
      <div class="emblemas-row">${emblemasHtml}</div>
    </div>`;
}

function slideSupervisorCapa(nome, emblemaChave) {
  const foto = FOTOS_SUPERVISORES[normalizarNomeFoto(nome)];
  const fotoHtml = foto
    ? `<div class="quadro"><img src="${foto}" alt="${nome}"></div>`
    : `<div class="quadro contido"><div class="quadro-fallback">${iniciais(nome)}</div></div>`;
  return `
    <div class="slide supervisor-capa">
      <h1>Resultado 4 Pilares</h1>
      <div class="trio">
        ${fotoHtml}
        <div class="quadro contido"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
        <div class="quadro contido"><img src="${EMBLEMAS[emblemaChave]}" alt="${emblemaChave}"></div>
      </div>
      <div class="subtitulo-nome">Supervisor ${nome}</div>
    </div>`;
}

function corPct(pct) {
  if (pct >= 1) return "good";
  if (pct >= 0.7) return "warn";
  return "bad";
}

function linhaPilar(label, p) {
  const cor = corPct(p.pct);
  const largura = Math.min(p.pct * 100, 100);
  return `
    <div class="pilar-linha">
      <div class="topo">
        <span>${label}</span>
        <span style="color:var(--${cor})">${fmtPct(p.pct)}</span>
      </div>
      <div class="track"><div class="fill" style="width:${largura}%;background:var(--${cor})"></div></div>
      <div class="sub">Meta ${p.meta.toLocaleString("pt-BR", { maximumFractionDigits: 2 })} · Realizado ${p.real.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}</div>
    </div>`;
}

function slideRcaPilares(rca, emblemaChave) {
  const foto = FOTOS_RCAS[normalizarNomeFoto(rca.nome)];
  const fotoHtml = foto
    ? `<img class="avatar" src="${foto}" alt="${rca.nome}">`
    : `<div class="avatar-fallback">${iniciais(rca.nome)}</div>`;
  return `
    <div class="slide rca-slide">
      <div class="rca-topo">
        <img class="rca-logo-friato" src="__LOGO_FRIATO_URI__" alt="Friato Alimentos">
        <h1 class="rca-titulo">Resultado 4 Pilares</h1>
        <img class="rca-emblema" src="${EMBLEMAS[emblemaChave]}" alt="${emblemaChave}">
      </div>
      <div class="rca-perfil">
        ${fotoHtml}
        <div class="rca-nome">${rca.nome}</div>
        <div class="rca-sub">RCA ${rca.codigo} · ${rca.rota}</div>
      </div>
      <div class="rca-pilares">
        ${linhaPilar("Financeiro", rca.pilares.financeiro)}
        ${linhaPilar("Margem", rca.pilares.margem)}
        ${linhaPilar("Mix", rca.pilares.mix)}
        ${linhaPilar("Positivação", rca.pilares.positivacao)}
      </div>
      <div class="rca-rodape">Supervisor ${rca.supervisor}</div>
    </div>`;
}

function _media(lista) {
  return lista.length ? lista.reduce((s, v) => s + v, 0) / lista.length : 0;
}

// Monta um "RCA" sintético com os totais do time — mesmo cálculo do
// Painel do Gerente (painel_pilares/gerar_painel.py: agregarTime).
function agregarTime(rcas, nomeSupervisor) {
  const somarMeta = campo => rcas.reduce((s, r) => s + r.pilares[campo].meta, 0);
  const somarReal = campo => rcas.reduce((s, r) => s + r.pilares[campo].real, 0);
  const pilar = campo => {
    const meta = somarMeta(campo);
    const real = somarReal(campo);
    return { meta, real, pct: meta ? real / meta : 0 };
  };
  const pilarMedia = campo => {
    const meta = somarMeta(campo) / (rcas.length || 1);
    const real = somarReal(campo) / (rcas.length || 1);
    return { meta, real, pct: meta ? real / meta : 0 };
  };
  // 01/12/2026: fechamento pelo portal traz o resultado da supervisão (= 3309 SUP), com margem e mix ponderados
  const eq = (DADOS.equipes_portal || {})[nomeSupervisor];
  const doPortal = campo => {
    const p = eq[campo];
    return { meta: p.meta, real: p.real, pct: p.meta ? p.real / p.meta : 0 };
  };
  return {
    codigo: "EQUIPE",
    nome: nomeSupervisor,
    rota: `${rcas.length} RCA${rcas.length > 1 ? "s" : ""}`,
    supervisor: nomeSupervisor,
    pilares: eq ? {
      positivacao: doPortal("positivacao"),
      margem: doPortal("margem"),
      mix: doPortal("mix"),
      financeiro: doPortal("financeiro"),
    } : {
      positivacao: pilar("positivacao"),
      margem: pilarMedia("margem"),
      mix: pilarMedia("mix"),
      financeiro: pilar("financeiro"),
    },
    recompra_pct: _media(rcas.map(r => r.recompra_pct)),
  };
}

// Regra oficial do slide "RECOMPRA": >=30% grave, 20-29% precisa baixar
// para 20%, <20% está no caminho dos 10% (o ideal).
function corRecompra(pct) {
  if (pct >= 0.3) return "bad";
  if (pct >= 0.2) return "warn";
  return "good";
}

function classeRecompra(pct) {
  if (pct >= 0.3) return "alerta";
  if (pct < 0.2) return "baixo";
  return "";
}

function slideEquipePilares(nomeSupervisor, emblemaChave) {
  const rcas = (DADOS.rcas_pilares || []).filter(r => r.supervisor === nomeSupervisor);
  if (!rcas.length) return "";
  const time = agregarTime(rcas, nomeSupervisor);
  const foto = FOTOS_SUPERVISORES[normalizarNomeFoto(nomeSupervisor)];
  const fotoHtml = foto
    ? `<img class="avatar" src="${foto}" alt="${nomeSupervisor}">`
    : `<div class="avatar-fallback">${iniciais(nomeSupervisor)}</div>`;
  return `
    <div class="slide rca-slide">
      <div class="rca-topo">
        <img class="rca-logo-friato" src="__LOGO_FRIATO_URI__" alt="Friato Alimentos">
        <h1 class="rca-titulo">Resultado 4 Pilares</h1>
        <img class="rca-emblema" src="${EMBLEMAS[emblemaChave]}" alt="${emblemaChave}">
      </div>
      <div class="rca-perfil">
        ${fotoHtml}
        <div class="rca-nome">${time.nome}</div>
        <div class="rca-sub">RCA Equipe · ${time.rota}</div>
      </div>
      <div class="rca-pilares">
        ${linhaPilar("Financeiro", time.pilares.financeiro)}
        ${linhaPilar("Margem", time.pilares.margem)}
        ${linhaPilar("Mix", time.pilares.mix)}
        ${linhaPilar("Positivação", time.pilares.positivacao)}
      </div>
      <div class="rca-stat"><span>Recompra</span><span style="color:var(--${corRecompra(time.recompra_pct)})">${fmtPct(time.recompra_pct)}</span></div>
      <div class="rca-rodape">Supervisor ${time.nome}</div>
    </div>`;
}

function slidesEquipeSupervisor(nomeSupervisor, emblemaChave) {
  const rcas = (DADOS.rcas_pilares || []).filter(r => r.supervisor === nomeSupervisor);
  return rcas.map(rca => slideRcaPilares(rca, emblemaChave));
}

function slideDepartamentosCapa() {
  const mesNome = (DADOS.mes || "").split(" ")[0].toUpperCase();
  return `
    <div class="slide departamentos-capa">
      <div class="logo-topo esq"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      <div class="logo-topo dir"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      <div class="titulo-wrap">
        <h1>Realizado Departamentos<br>${mesNome} por Supervisão</h1>
      </div>
      <div class="foto-produtos"><img src="__PRODUTOS_FRIATO_URI__" alt="Produtos Friato"></div>
    </div>`;
}

const CATEGORIAS_DEPARTAMENTOS = ["bacon", "bovino", "batata", "suino", "calabresa", "paes", "frescais", "lacteos", "thermo"];

/* 01/12/2026 (fechamento de novembro pelo portal): o portal mede departamento em R$ (meta x vendido de cada
   vendedor), não em clientes por categoria. Com DADOS.departamentos_fonte === "portal" cada célula mostra o %
   da meta do departamento (verde = bateu) e a linha de cima mostra a meta da equipe. */
function fmtMilReais(v) { return "R$ " + (v / 1000).toLocaleString("pt-BR", { maximumFractionDigits: 0 }) + " mil"; }

function slideEquipeDepartamentosPortal(supervisorChave, supervisorNome) {
  const rcas = (DADOS.rcas_departamentos || []).filter(r => r.supervisor === supervisorChave);
  if (!rcas.length) return "";
  const cats = DADOS.departamentos_categorias || [];
  const pctCel = (real, meta) => meta ? Math.round(real / meta * 100) + "%" : "–";
  const soma = (c, campo) => rcas.reduce((s, r) => s + ((r.categorias[c] || {})[campo] || 0), 0);
  const linhaHtml = r => `
    <tr>
      <td class="nome-col">${r.codigo} - ${r.nome}</td>
      ${cats.map(([c]) => {
        const cat = r.categorias[c] || { meta: 0, real: 0, bateu: false };
        return `<td class="${cat.bateu ? "bateu" : "nao-bateu"}">${pctCel(cat.real, cat.meta)}</td>`;
      }).join("")}
    </tr>`;
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo">Equipe ${supervisorNome} · Departamentos (% da meta)</h1>
      <table class="tabela-departamentos">
        <thead>
          <tr class="linha-minimo">
            <th class="corner">Meta da equipe</th>
            ${cats.map(([c]) => `<th>${fmtMilReais(soma(c, "meta"))}</th>`).join("")}
          </tr>
          <tr class="linha-categoria">
            <th class="corner">RCA · Vendedor</th>
            ${cats.map(([, rotulo]) => `<th>${rotulo}</th>`).join("")}
          </tr>
        </thead>
        <tbody>
          ${rcas.map(linhaHtml).join("")}
          <tr class="total">
            <td class="nome-col">EQUIPE</td>
            ${cats.map(([c]) => `<td>${pctCel(soma(c, "real"), soma(c, "meta"))}</td>`).join("")}
          </tr>
        </tbody>
      </table>
    </div>`;
}

function slideEquipeDepartamentos(supervisorChave, supervisorNome) {
  if (DADOS.departamentos_fonte === "portal") return slideEquipeDepartamentosPortal(supervisorChave, supervisorNome);
  const rcas = (DADOS.rcas_departamentos || []).filter(r => r.supervisor === supervisorChave);
  if (!rcas.length) return "";
  const primeira = rcas[0].categorias;

  const linhaHtml = r => `
    <tr>
      <td class="nome-col">${r.codigo} - ${r.nome}</td>
      ${CATEGORIAS_DEPARTAMENTOS.map(c => {
        const cat = r.categorias[c];
        return `<td class="${cat.bateu ? "bateu" : "nao-bateu"}">${Math.round(cat.real)}</td>`;
      }).join("")}
    </tr>`;

  const totais = CATEGORIAS_DEPARTAMENTOS.map(c => rcas.reduce((s, r) => s + r.categorias[c].real, 0));

  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo">Equipe ${supervisorNome}</h1>
      <table class="tabela-departamentos">
        <thead>
          <tr class="linha-minimo">
            <th class="corner">${supervisorNome}</th>
            ${CATEGORIAS_DEPARTAMENTOS.map(c => `<th>Mínimo ${Math.round(primeira[c].meta)}</th>`).join("")}
          </tr>
          <tr class="linha-categoria">
            <th class="corner">RCA · Vendedor</th>
            ${CATEGORIAS_DEPARTAMENTOS.map(c => `<th>${primeira[c].label}</th>`).join("")}
          </tr>
        </thead>
        <tbody>
          ${rcas.map(linhaHtml).join("")}
          <tr class="total">
            <td class="nome-col">TOTAL</td>
            ${totais.map(t => `<td>${Math.round(t)}</td>`).join("")}
          </tr>
        </tbody>
      </table>
    </div>`;
}

/* ---------- Proposta Digital (treinamento apresentado pelos supervisores) ---------- */
function pdFone(nome) {
  const uri = PROPOSTA_DIGITAL_IMGS[nome];
  return uri ? `<div class="pd-fone"><img src="${uri}" alt="Tela da Proposta Digital"></div>` : "";
}

function pdItens(itens) {
  return `<div class="pd-lista">${itens.map((t, i) => `
    <div class="pd-item"><div class="n">${i + 1}</div><div class="t">${t}</div></div>`).join("")}</div>`;
}

function pdSlide(fone, passo, titulo, corpo) {
  return `
    <div class="slide pd">
      ${logosEvolucao()}
      <div class="pd-grade">
        ${pdFone(fone)}
        <div>
          ${passo ? `<span class="pd-passo">${passo}</span>` : ""}
          <h1>${titulo}</h1>
          ${corpo}
        </div>
      </div>
    </div>`;
}

// Exemplo real do texto que o botão "Enviar texto no WhatsApp" monta (06/11/2026).
const PD_TEXTO_WHATS = `<b>PROPOSTA FRIATO - 06/11/2026</b>

<b>7664 - MORTADELA DEF. FATIADA FRIATO</b>
Estoque: 8 un (1,6 kg)
Proposta: 3 cx / 9,6 kg / 48 un
Preço: R$ 21,90/kg (R$ 4,38/un)

<b>21620 - BACON FATIADO PAMPLONA</b>
Estoque: 3 un (0,75 kg)
Proposta: 2 cx / 6 kg / 24 un
Preço: R$ 24,50/kg (R$ 6,13/un)`;

function slidesPropostaDigital(chaveEscolhida) {
  if (!Object.keys(PROPOSTA_DIGITAL_IMGS).length) return [];
  return [
    pdSlide("1_inicio", "Novidade", "Proposta Digital",
      `<div class="pd-sub">Vender pelo estoque do cliente, direto no celular</div>` + pdItens([
        `<b>Conte</b> o estoque do cliente na loja`,
        `<b>Monte</b> a proposta em kg, com o preço`,
        `<b>Envie</b> a proposta pronta no WhatsApp do cliente`,
        `246 produtos com foto, separados como na loja<small>Produtos de Ilha · Geladeira · Defumados e Mortadela · Balcão</small>`,
      ])),
    pdSlide("2_aviso", "Passo 1", "Abra o seu link e toque no local da loja", pdItens([
      `Cada vendedor tem o <b>seu link</b><small>O supervisor manda no WhatsApp. Salve na tela inicial do celular.</small>`,
      `Toque no local que você está conferindo<small>Ilha, Geladeira, Defumados e Mortadela ou Balcão. Os produtos aparecem por grupo.</small>`,
      `Na Geladeira e nos Defumados aparece o aviso<small>Verificar a <b>data de validade</b> e a <b>precificação</b> antes de seguir.</small>`,
    ])),
    pdSlide("3_cartao", "Passo 2", "Conte o estoque e faça a proposta", pdItens([
      `<b>Estoque do cliente</b> (quadro verde)<small>Conte na gôndola, em unidades. No Balcão, em quilos.</small>`,
      `<b>Proposta (KG)</b><small>O + e o − andam de caixa em caixa. O app mostra quantas caixas dá.</small>`,
      `<b>Preço/kg</b><small>Digite o preço. Nos pacotes, o preço por unidade aparece sozinho.</small>`,
    ])),
    pdSlide("4_resumo", "Passo 3", "Confira o resumo e envie no WhatsApp",
      `<div class="pd-duas"><div><div class="pd-whats-rotulo">O cliente recebe assim:</div><div class="pd-whats">${PD_TEXTO_WHATS}</div></div>` + pdItens([
        `<b>Resumo da proposta</b> mostra tudo na ordem da loja<small>Dá para corrigir o preço ali mesmo.</small>`,
        `<b>Enviar texto no WhatsApp</b> abre a conversa com a proposta pronta<small>É só escolher o cliente e mandar.</small>`,
        `<b>Nova visita</b> limpa tudo<small>Estoque, proposta e preços, para o próximo cliente.</small>`,
      ]) + `</div>`),
    pdSlide("1_inicio", "Combinado", "Como vamos usar", pdItens([
      `Em cada visita: <b>contar → propor → enviar</b>`,
      `Use sempre o <b>seu link</b><small>Cada abertura e cada envio contam no painel de uso da equipe.</small>`,
      `Dúvida ou produto faltando? <b>Fale com o seu supervisor.</b>`,
    ])),
    slidePropostaAcompanhamento(chaveEscolhida),
  ];
}

// Painel de uso AO VIVO (proposta-digital/uso.html) dentro do slide. O iframe só
// carrega quando o slide aparece (data-src → src em ir()). No modo equipe, ?sup=
// mostra só a equipe do supervisor que está apresentando.
const PD_URL_USO = "https://edmarr123.github.io/proposta-digital/uso.html";

function slidePropostaAcompanhamento(chaveEscolhida) {
  const url = PD_URL_USO + (chaveEscolhida ? "?sup=" + encodeURIComponent(chaveEscolhida) : "");
  return `
    <div class="slide pd">
      ${logosEvolucao()}
      <div class="pd-grade pd-acomp">
        <div class="pd-tela"><iframe data-src="${url}" title="Painel de uso da Proposta Digital"></iframe></div>
        <div>
          <span class="pd-passo">Acompanhamento</span>
          <h1>Painel do supervisor</h1>
          ${pdItens([
            `Por vendedor: quantas vezes <b>abriu</b> e quantas propostas <b>enviou</b><small>Hoje · 7 dias · Mês</small>`,
            `<b>Zero em vermelho</b> = ainda não usou<small>O supervisor acompanha a equipe pelo painel.</small>`,
            `Os números são <b>ao vivo</b><small>Toque no título do painel para atualizar.</small>`,
          ])}
          <a class="pd-abrir" href="${url}" target="_blank" rel="noopener">Abrir o painel em outra aba ↗</a>
        </div>
      </div>
    </div>`;
}

/* ---------- Campanha Excelência (dados do placar: placar_excelencia/resultado.json) ---------- */
const EXC = DADOS.excelencia;
const MESES_EXC = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];
function fmtInt(v) { return Math.round(v || 0).toLocaleString("pt-BR"); }
function excPeriodoTxt() {
  if (!EXC) return "";
  const mes = MESES_EXC[Number(EXC.periodo.slice(3, 5)) - 1] || "";
  return "Resultado de " + mes + (EXC.fechado ? " (mês fechado)" : " (parcial até " + EXC.periodo.slice(-10, -5) + ")");
}
function slideExcelenciaImagem(uri) {
  return `<div class="slide imagem-cheia"><img src="${uri}" alt="Campanha Excelência"></div>`;
}
// 01/12/2026: exc/periodo/sufixo opcionais para repetir os slides com a soma Outubro + Novembro (EXC_SOMA)
function slideExcelenciaEquipe(chave, nome, exc = EXC, periodo = excPeriodoTxt(), sufixo = "") {
  const EXC = exc;
  if (!EXC || !EXC.equipes || !EXC.equipes[chave]) return "";
  const rcas = EXC.equipes[chave].slice().sort((a, b) => b.pts - a.pts);
  const tot = EXC.totais.find(t => t.sup === chave) || { pts: 0, pos: 0, peso: 0 };
  const lugar = EXC.totais.findIndex(t => t.sup === chave) + 1;
  const meta = (EXC.meta_sup || {})[chave];
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo"${sufixo ? ' style="font-size:clamp(20px,2.3vw,34px)"' : ""}>Excelência · Equipe ${nome}${sufixo}</h1>
      <p class="exc-sub">${periodo} · <b>${fmtInt(tot.pts)} pontos</b> · ${lugar}º lugar entre as equipes${meta ? ` · vendido ${fmtInt(tot.peso)} kg de ${fmtInt(meta)} kg (${fmtPct(tot.peso / meta)})` : ""}</p>
      <table class="tabela-excelencia">
        <thead><tr><th>RCA · Vendedor</th><th>Positivações</th><th>Peso (kg)</th><th>Pontos</th></tr></thead>
        <tbody>
          ${rcas.map((r, i) => `
          <tr class="${i === 0 ? "lider" : ""}">
            <td class="nome-col">${i === 0 ? "🏆 " : ""}${r.cod} - ${r.nome}</td>
            <td class="${r.pos < 5 ? "pouco" : ""}">${r.pos}</td>
            <td>${fmtNum1(r.peso)}</td>
            <td class="pts">${fmtInt(r.pts)}</td>
          </tr>`).join("")}
          <tr class="total"><td class="nome-col">TOTAL</td><td>${tot.pos}</td><td>${fmtNum1(tot.peso)}</td><td class="pts">${fmtInt(tot.pts)}</td></tr>
        </tbody>
      </table>
    </div>`;
}
function slideExcelenciaDesafios(exc = EXC, periodo = excPeriodoTxt(), sufixo = "") {
  const EXC = exc;
  if (!EXC || !EXC.duelos) return "";
  const por = {}; EXC.totais.forEach(t => { por[t.sup] = t; });
  const nomeSup = c => (SUPERVISORES.find(s => s.chave === c) || { nome: c }).nome;
  const lado = (t, venceu) => {
    const foto = FOTOS_SUPERVISORES[normalizarNomeFoto(t.sup)];
    return `<div class="exc-lado${venceu ? " venceu" : ""}">
      ${foto ? `<img src="${foto}" alt="${nomeSup(t.sup)}">` : `<span class="ini">${iniciais(nomeSup(t.sup))}</span>`}
      <div class="nome">${venceu ? "🏆 " : ""}${nomeSup(t.sup)}</div>
      <div class="pts">${fmtInt(t.pts)}</div><div class="lbl">pontos</div>
      ${venceu ? `<span class="vence">Venceu o desafio</span>` : ""}
    </div>`;
  };
  const cards = EXC.duelos.map(([a, b]) => {
    const A = por[a], B = por[b];
    if (!A || !B) return "";
    const v = A.pts >= B.pts ? A : B, p = v === A ? B : A;
    return `<div class="exc-duelo"><h3>Desafio ${nomeSup(a)} x ${nomeSup(b)}</h3>
      <div class="exc-lados">${lado(v, true)}<span class="exc-vs">VS</span>${lado(p, false)}</div>
      <div class="exc-dif">Diferença: <b>${fmtInt(v.pts - p.pts)} pontos</b></div></div>`;
  }).join("");
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo"${sufixo ? ' style="font-size:clamp(20px,2.3vw,34px)"' : ""}>Resultado Desafio Excelência${sufixo}</h1>
      <p class="exc-sub">${periodo} · supervisor x supervisor, por pontos da campanha</p>
      <div class="exc-duelos">${cards}</div>
    </div>`;
}

const EXC_SOMA = DADOS.excelencia_soma;
function excSomaTxt() {
  return EXC_SOMA ? (EXC_SOMA.titulo || "Soma dos meses") + " · soma dos meses fechados" : "";
}

function slideRecompraLegenda() {
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo">Recompra</h1>
      <div class="recompra-legenda-lista">
        <div class="recompra-legenda-linha">
          <span class="bullet">•</span> ACIMA DE <span class="badge bad">30%</span>
          <span class="msg bad">GRAVE BAIXAR URGENTE!</span>
        </div>
        <div class="recompra-legenda-linha">
          <span class="bullet">•</span> DE <span class="valor warn">21%</span> A <span class="valor warn">29%</span>
          <span class="msg warn">BAIXA PARA 20%</span>
        </div>
        <div class="recompra-legenda-linha">
          <span class="bullet">•</span> ABAIXO DE <span class="valor good">20%</span>
          <span class="msg good">ESTÁ NO CAMINHO DOS 10%</span>
        </div>
      </div>
    </div>`;
}

function slideRecompraEquipe(supervisorChave, supervisorNome) {
  const rcas = (DADOS.rcas_pilares || []).filter(r => r.supervisor === supervisorChave);
  if (!rcas.length) return "";
  const mesNome = (DADOS.mes || "").split(" ")[0].toUpperCase();

  const linha = r => {
    const positivacao = Math.round(r.pilares.positivacao.real);
    const qtdRecompra = Math.round(r.recompra_pct * positivacao);
    return { codigoNome: `${r.codigo} - ${r.nome}${r.rota ? " - " + r.rota : ""}`, positivacao, qtdRecompra, pct: r.recompra_pct };
  };
  const linhas = rcas.map(linha);
  const totalPositivacao = linhas.reduce((s, l) => s + l.positivacao, 0);
  const totalRecompra = linhas.reduce((s, l) => s + l.qtdRecompra, 0);
  const totalPct = totalPositivacao ? totalRecompra / totalPositivacao : 0;

  const linhaHtml = l => `
    <tr>
      <td class="nome-col">${l.codigoNome}</td>
      <td>${l.positivacao}</td>
      <td>${l.qtdRecompra}</td>
      <td class="pct ${classeRecompra(l.pct)}">${fmtPct(l.pct)}</td>
    </tr>`;

  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="recompra-titulo">Recompra Equipe ${supervisorNome}</h1>
      <table class="tabela-recompra">
        <thead><tr><th>${supervisorNome}</th><th>Positivação</th><th>${mesNome}</th><th>%</th></tr></thead>
        <tbody>
          ${linhas.map(linhaHtml).join("")}
          <tr class="total">
            <td class="nome-col">TOTAL</td>
            <td>${totalPositivacao}</td>
            <td>${totalRecompra}</td>
            <td class="pct ${classeRecompra(totalPct)}">${fmtPct(totalPct)}</td>
          </tr>
        </tbody>
      </table>
    </div>`;
}

// Um bloco por supervisor: divisor -> cada RCA do time -> resumo do time
// (nessa ordem — o resumo fecha o bloco, é o último slide da equipe).
const SUPERVISORES = [
  { chave: "LEANDRO", nome: "Leandro", emblema: "gladiadores" },
  { chave: "LUCAS", nome: "Lucas", emblema: "supremos" },  // equipe do LUCAS desde 16/10/2026 (era Veteranos, do RICARDO); Equipe Supremos desde 03/11
  { chave: "RICHARD", nome: "Richard", emblema: "titans" },
  { chave: "RODRIGO", nome: "Rodrigo", emblema: "imperadores" },
  { chave: "IDEGLAN", nome: "Ideglan", emblema: "aguia" },
  { chave: "FLAVIANE", nome: "Flaviane", emblema: "falcao" },
];

function slidesBlocoSupervisor(sup) {
  return [
    slideSupervisorCapa(sup.nome, sup.emblema),
    ...slidesEquipeSupervisor(sup.chave, sup.emblema),
    slideEquipePilares(sup.chave, sup.emblema),
  ];
}

function fmtMoedaSimples(v) {
  return "R$ " + Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function slideComissaoThermo() {
  const ganhadores = (DADOS.rcas_pilares || [])
    .filter(r => r.thermo && r.thermo.premio > 0)
    .sort((a, b) => b.thermo.premio - a.thermo.premio);
  if (!ganhadores.length) return "";
  const linhas = ganhadores.map(r => `
    <tr>
      <td class="cod">${r.codigo}</td>
      <td>${r.nome} - ${r.rota}</td>
      <td class="valor">${fmtMoedaSimples(r.thermo.premio)}</td>
    </tr>`).join("");
  return `
    <div class="slide comissao">
      ${logosEvolucao("__LOGO_FRIATO_URI__", "__LOGO_FRIATO_URI__")}
      <div class="comissao-corpo">
        <div class="comissao-titulo">
          <div>Comissão Extra de</div>
          <div class="pct-destaque">2%</div>
          <div>Thermoprocessado</div>
        </div>
        <table class="tabela-comissao">
          <thead><tr><th>Codusu</th><th>Nome</th><th>G. Termo</th></tr></thead>
          <tbody>${linhas}</tbody>
        </table>
      </div>
    </div>`;
}

/* Regra da SOMA (aba SOMAR 4 PILARES, coluna BI): participação acima de
   24,99% E margem acima de 17,99% no Industrializado Friato → prêmio de 1%
   sobre o valor vendido de industrializado. Calculado aqui pela regra. */
// Codusu tirados da Comissão Extra de 1% Industrializado por decisão do Edmar,
// mesmo batendo a regra (05/11/2026: 45 TIAGO, margem 18,00% em outubro).
// 01/12/2026: o Edmar liberou o Tiago ("pode rodar normal") — lista vazia a partir de novembro.
const FORA_COMISSAO_INDUSTRIALIZADO = [];

function slideComissaoIndustrializado() {
  const ganhadores = (DADOS.rcas_pilares || [])
    .filter(r => !FORA_COMISSAO_INDUSTRIALIZADO.includes(String(r.codigo)))
    // 01/12/2026: quem o Edmar tirou no mês (config_mes.json "fora_premio") chega com premio 0 — respeita
    .filter(r => !(r.industrializado && r.industrializado.premio === 0 && (DADOS.fora_premio_industrializado || []).includes(String(r.codigo))))
    .filter(r => r.industrializado && r.industrializado.participacao_pct > 0.2499 && r.industrializado.margem_pct > 0.1799)
    .map(r => ({ r, premio: Math.round(r.industrializado.real) / 100 }))
    .sort((a, b) => b.premio - a.premio);
  if (!ganhadores.length) return "";
  const pct = v => (v * 100).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "%";
  const linhas = ganhadores.map(({ r, premio }) => `
    <tr>
      <td class="cod">${r.codigo}</td>
      <td>${r.nome}${r.rota ? " - " + r.rota : ""}</td>
      <td class="num">${fmtMoedaSimples(r.industrializado.real)}</td>
      <td class="num">${pct(r.industrializado.participacao_pct)}</td>
      <td class="num">${pct(r.industrializado.margem_pct)}</td>
      <td class="valor">${fmtMoedaSimples(premio)}</td>
    </tr>`).join("");
  const total = ganhadores.reduce((t, g) => t + g.premio, 0);
  return `
    <div class="slide comissao">
      ${logosEvolucao("__LOGO_FRIATO_URI__", "__LOGO_FRIATO_URI__")}
      <div class="comissao-corpo">
        <div class="comissao-titulo">
          <div>Comissão Extra de</div>
          <div class="pct-destaque">1%</div>
          <div>Industrializado Friato</div>
        </div>
        <div class="comissao-regra">Participação acima de <b>24,99%</b> e margem acima de <b>17,99%</b> · prêmio de <b>1%</b> sobre o valor vendido de industrializado</div>
        <table class="tabela-comissao larga">
          <thead><tr><th>Codusu</th><th>Nome</th><th class="num">Vendido Industr.</th><th class="num">Particip.</th><th class="num">Margem</th><th class="num">Prêmio 1%</th></tr></thead>
          <tbody>${linhas}</tbody>
          <tfoot><tr><td></td><td>${ganhadores.length} vendedores</td><td></td><td></td><td></td><td class="valor">${fmtMoedaSimples(total)}</td></tr></tfoot>
        </table>
      </div>
    </div>`;
}

function slidePositivacaoDiaRegras() {
  const iconePessoas = `<svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`;
  const iconePlay = `<svg viewBox="0 0 24 24" fill="#2E5F7A" stroke="none"><polygon points="6,3 21,12 6,21"/></svg>`;
  const iconeDinheiro = `<svg viewBox="0 0 24 24" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/></svg>`;
  return `
    <div class="slide evolucao">
      ${logosEvolucao()}
      <h1 class="regras-titulo">Positivação Dia 15 e Dia 30</h1>
      <div class="regras-lista">
        <div class="regra-linha"><div class="icone">${iconePessoas}</div><div class="texto">Bater a positivação dia 15 = R$ 150,00</div></div>
        <div class="regra-linha"><div class="icone">${iconePlay}</div><div class="texto">Refazer a positivação do dia 16 a 30 + R$ 150,00</div></div>
        <div class="regra-linha"><div class="icone">${iconeDinheiro}</div><div class="texto">Total de R$ 300,00</div></div>
      </div>
    </div>`;
}

function slideGanhadoresPositivacao(campo, titulo) {
  const ganhadores = (DADOS.rcas_pilares || [])
    .filter(r => r[campo] && r[campo].premio > 0)
    .sort((a, b) => b[campo].premio - a[campo].premio);

  const corpo = ganhadores.length
    ? `<table class="tabela-comissao">
        <thead><tr><th>Codusu</th><th>Nome</th><th>Prêmio</th></tr></thead>
        <tbody>${ganhadores.map(r => `
          <tr>
            <td class="cod">${r.codigo}</td>
            <td>${r.nome} - ${r.rota}</td>
            <td class="valor">${fmtMoedaSimples(r[campo].premio)}</td>
          </tr>`).join("")}</tbody>
      </table>`
    : `<div class="sem-ganhadores">
        <div class="icone-vazio">🏆</div>
        <div class="texto-vazio">Sem ganhadores</div>
        <div class="sub-vazio">Ninguém bateu essa meta neste período</div>
      </div>`;

  return `
    <div class="slide evolucao">
      ${logosEvolucao("__LOGO_FRIATO_URI__", "__LOGO_FRIATO_URI__")}
      <div class="comissao-corpo">
        <div class="comissao-titulo"><div>${titulo}</div></div>
        ${corpo}
      </div>
    </div>`;
}

function slideDestaqueCapa(titulo) {
  return `
    <div class="slide destaque-capa"><div class="destaque-capa-inner">
      <div class="destaque-capa-arte">
        <div class="destaque-capa-circulo"></div>
        <img class="destaque-capa-foto" src="__VENDEDOR_TROFEU_URI__" alt="${titulo}">
      </div>
      <div class="destaque-capa-texto">
        <h1>${titulo}</h1>
        <div class="subtitulo">Melhor Perfomance 04 Pilares</div>
        <ul class="destaque-capa-lista">
          <li>Faturamento</li>
          <li>Positivação</li>
          <li>Mix Médio</li>
          <li>Margem</li>
        </ul>
        <div class="logo-friato-rodape"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      </div>
    </div></div>`;
}

function slideVendedorDestaqueCapa() { return slideDestaqueCapa("Vendedor Destaque"); }
function slideSupervisorDestaqueCapa() { return slideDestaqueCapa("Supervisor Destaque"); }

function slideJantarExclusivo() {
  return `
    <div class="slide premio-capa">
      <div class="logo-topo esq"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      <div class="logo-topo dir"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      <div class="premio-titulo">Jantar Exclusivo com<br>Acompanhante</div>
      <img class="premio-logo" src="__GRAMADO_URI__" alt="Gramado Churrascaria">
    </div>`;
}

// 04/12/2026 (pedido do Edmar): Vendedor e Supervisor Destaque não ganham mais
// o jantar — só o troféu. Este slide entra no lugar do Jantar + Ambiente.
function slidePremioTrofeu(titulo) {
  const trofeu = `
    <svg class="premio-trofeu" viewBox="0 0 200 250" role="img" aria-label="Troféu">
      <defs>
        <linearGradient id="ouroTrofeu" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stop-color="#B8860B"/>
          <stop offset="0.45" stop-color="#FFE066"/>
          <stop offset="0.7" stop-color="#F3C500"/>
          <stop offset="1" stop-color="#B8860B"/>
        </linearGradient>
      </defs>
      <path d="M52,44 H24 C24,92 40,108 66,112" fill="none" stroke="url(#ouroTrofeu)" stroke-width="11" stroke-linecap="round"/>
      <path d="M148,44 H176 C176,92 160,108 134,112" fill="none" stroke="url(#ouroTrofeu)" stroke-width="11" stroke-linecap="round"/>
      <path d="M48,22 H152 V78 C152,118 128,144 100,144 C72,144 48,118 48,78 Z" fill="url(#ouroTrofeu)"/>
      <polygon points="100,52 108,72 129,72 112,85 118,105 100,93 82,105 88,85 71,72 92,72" fill="#FFF6C8" opacity="0.9"/>
      <rect x="90" y="144" width="20" height="34" fill="url(#ouroTrofeu)"/>
      <rect x="66" y="176" width="68" height="16" rx="4" fill="url(#ouroTrofeu)"/>
      <rect x="52" y="192" width="96" height="40" rx="5" fill="#1A1A1A"/>
      <rect x="72" y="203" width="56" height="18" rx="2" fill="url(#ouroTrofeu)"/>
    </svg>`;
  return `
    <div class="slide premio-capa">
      <div class="logo-topo esq"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      <div class="logo-topo dir"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      <div class="premio-titulo">Premiação<br>${titulo}</div>
      ${trofeu}
      <div class="premio-trofeu-legenda">Troféu ${titulo}</div>
    </div>`;
}

function slidePremioAmbiente() {
  return `
    <div class="slide premio-grade">
      <div class="premio-grid">
        <div class="quadro"><img class="marca" src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
        <div class="quadro"><img class="foto" src="__RESTAURANTE_INTERIOR_URI__" alt="Ambiente do restaurante"></div>
        <div class="quadro buffet"><img class="foto" src="__RESTAURANTE_BUFFET_URI__" alt="Buffet do restaurante"></div>
        <div class="quadro"><img class="marca" src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      </div>
    </div>`;
}

function slideCampanhaAgosto() {
  const linhas = [
    ["50 CXS", "R$ 100,00"],
    ["100 CXS", "R$ 150,00"],
    ["200 CXS", "R$ 200,00"],
    ["250 CXS", "R$ 300,00"],
    ["300 CXS", "R$ 400,00"],
  ].map(([caixas, valor]) => `<tr><td>${caixas}</td><td>${valor}</td></tr>`).join("");
  return `
    <div class="slide campanha-agosto"><div class="campanha-agosto-inner">
      <div class="campanha-faixa">Campanha Agosto 2026</div>
      <div class="campanha-direita">
        <h1 class="campanha-titulo">Premiação</h1>
        <table class="tabela-campanha"><tbody>${linhas}</tbody></table>
        <div class="campanha-produto">
          <div class="logo-box"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
          <span>Hambúrguer Friato</span>
        </div>
      </div>
      <div class="campanha-selo">★</div>
    </div></div>`;
}

function ganhadorBadge(g) {
  const foto = FOTOS_RCAS[normalizarNomeFoto(g.nome)];
  const fotoHtml = foto
    ? `<img src="${foto}" alt="${g.nome}">`
    : `<div class="gb-fallback">${iniciais(g.nome)}</div>`;
  return `
    <div class="ganhador-badge">
      <div class="gb-quadro"><div class="gb-anel">${fotoHtml}</div></div>
      <div class="gb-nome">${g.nome} · RCA ${g.codigo}</div>
    </div>`;
}

function slideGanhadoresCampanha(faixa, grupo, pagina, totalPaginas) {
  const metade = Math.ceil(grupo.length / 2);
  const colEsq = grupo.slice(0, metade);
  const colDir = grupo.slice(metade);
  const corpo = grupo.length
    ? `
      <div class="ganhadores-col">${colEsq.map(ganhadorBadge).join("")}</div>
      <div class="ganhadores-premio">
        <div class="nivel">${faixa.nivel}º Nível</div>
        <div class="titulo">Premiação</div>
        <div class="caixas">${faixa.caixas_min} caixas</div>
        <div class="valor">${fmtMoedaSimples(faixa.valor)}</div>
      </div>
      <div class="ganhadores-col">${colDir.map(ganhadorBadge).join("")}</div>`
    : `
      <div class="ganhadores-premio">
        <div class="nivel">${faixa.nivel}º Nível</div>
        <div class="titulo">Premiação</div>
        <div class="caixas">${faixa.caixas_min} caixas</div>
        <div class="valor">${fmtMoedaSimples(faixa.valor)}</div>
      </div>
      <div class="ganhadores-sem">Sem ganhadores<br>nesta faixa</div>`;
  return `
    <div class="slide ganhadores-campanha"><div class="ganhadores-campanha-inner">
      <div class="ganhadores-logo-topo esq"><img src="__LOGO_URI__" alt="T&amp;T Alimentos"></div>
      <div class="ganhadores-logo-topo dir"><img src="__LOGO_FRIATO_URI__" alt="Friato Alimentos"></div>
      <div class="ganhadores-titulo">Ganhadores</div>
      <div class="ganhadores-linha"></div>
      <div class="ganhadores-corpo">${corpo}</div>
      ${totalPaginas > 1 ? `<div class="ganhadores-pagina">${pagina} / ${totalPaginas}</div>` : ""}
    </div></div>`;
}

function slidesGanhadoresCampanha() {
  const faixas = DADOS.campanha_hamburguer || [];
  const porSlide = 6;
  return faixas.flatMap(faixa => {
    if (!faixa.ganhadores.length) return [slideGanhadoresCampanha(faixa, [], 1, 1)];
    const grupos = [];
    for (let i = 0; i < faixa.ganhadores.length; i += porSlide) grupos.push(faixa.ganhadores.slice(i, i + porSlide));
    return grupos.map((grupo, idx) => slideGanhadoresCampanha(faixa, grupo, idx + 1, grupos.length));
  });
}

function fmtPctResultado(v) {
  return (v * 100).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "%";
}

function linhaResultado(label, valorMeta, valorReal, pct) {
  return `<tr><td>${label}</td><td>${valorMeta}</td><td>${valorReal}</td><td class="pct">${fmtPctResultado(pct)}</td></tr>`;
}

function tabelaResultado(vendedor) {
  const p = vendedor.pilares;
  const t = vendedor.tendencia;
  const linhas = [
    linhaResultado("Positivação", Math.round(p.positivacao.meta), Math.round(p.positivacao.real), p.positivacao.pct),
    linhaResultado("Margem", p.margem.meta.toFixed(2) + "%", p.margem.real.toFixed(2) + "%", p.margem.pct),
    linhaResultado("Mix", p.mix.meta.toFixed(2), p.mix.real.toFixed(2), p.mix.pct),
    linhaResultado("Faturamento R$ (Tendência)", fmtMoedaSimples(t.meta), fmtMoedaSimples(t.projetado), t.pct),
  ].join("");
  return `
    <table class="tabela-resultado">
      <thead><tr><th>Indicadores</th><th>Meta</th><th>Realizado</th><th>%</th></tr></thead>
      <tbody>
        ${linhas}
        <tr class="media"><td colspan="3">Média 04 Pilares</td><td class="pct">${fmtPctResultado(vendedor.media_4_pilares)}</td></tr>
      </tbody>
    </table>`;
}

function badgeVendedor(vendedor) {
  const foto = FOTOS_RCAS[normalizarNomeFoto(vendedor.nome)];
  const fotoHtml = foto
    ? `<img class="foto-vendedor" src="${foto}" alt="${vendedor.nome}">`
    : `<div class="foto-fallback">${iniciais(vendedor.nome)}</div>`;
  return `
    <div class="badge-vendedor">
      <div class="anel">
        <img class="logo-mini" src="__LOGO_URI__" alt="T&amp;T">
        ${fotoHtml}
      </div>
      <div class="legenda">Vendedor ${vendedor.nome} · RCA ${vendedor.codigo}</div>
    </div>`;
}

function resultadoCabecalho(titulo) {
  return `
    <div class="resultado-cabecalho">
      <img class="logo-tt" src="__LOGO_URI__" alt="T&amp;T Alimentos">
      <img class="logo-friato" src="__LOGO_FRIATO_URI__" alt="Friato Alimentos">
      <h1>${titulo}</h1>
    </div>`;
}

function slideResultadoDivisor() {
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Resultado")}
      <div class="resultado-onda"></div>
    </div></div>`;
}

function slideResultadoReveal(vendedor) {
  const corpo = vendedor
    ? tabelaResultado(vendedor)
    : `<div class="resultado-vazio">Ninguém bateu os 4 pilares ainda este mês</div>`;
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Resultado")}
      <div class="resultado-subtitulo">Vendedor Destaque Foi........</div>
      <div class="resultado-corpo">${corpo}</div>
      <div class="resultado-onda"></div>
    </div></div>`;
}

function slideVendedorDestaqueTabela(vendedor) {
  if (!vendedor) return "";
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Vendedor Destaque")}
      <div class="resultado-subtitulo">${vendedor.nome}</div>
      <div class="resultado-corpo">${tabelaResultado(vendedor)}${badgeVendedor(vendedor)}</div>
      <div class="resultado-onda"></div>
    </div></div>`;
}

function slideVendedorDestaqueEstrategia(vendedor) {
  if (!vendedor) return "";
  const alvo = `
    <div class="estrategia-alvo">
      <div class="anel-alvo anel-1"></div>
      <div class="anel-alvo anel-2"></div>
      <div class="anel-alvo anel-3"></div>
      <svg class="dardo" viewBox="0 0 100 30">
        <polygon points="0,15 70,8 70,22" fill="var(--accent)"/>
        <rect x="68" y="12" width="20" height="6" fill="#333"/>
        <polygon points="88,6 100,15 88,24" fill="#333"/>
      </svg>
    </div>`;
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Vendedor Destaque")}
      <div class="resultado-subtitulo">${vendedor.nome}</div>
      <div class="resultado-corpo">${badgeVendedor(vendedor)}${alvo}</div>
      <div class="resultado-onda"></div>
      <div class="resultado-banner">Estratégia do Campeão</div>
    </div></div>`;
}

function badgeSupervisor(supervisor) {
  const foto = FOTOS_SUPERVISORES[normalizarNomeFoto(supervisor.supervisor)];
  const fotoHtml = foto
    ? `<img class="foto-vendedor" src="${foto}" alt="${supervisor.supervisor}">`
    : `<div class="foto-fallback">${iniciais(supervisor.supervisor)}</div>`;
  return `
    <div class="badge-vendedor">
      <div class="anel">
        <img class="logo-mini" src="__LOGO_URI__" alt="T&amp;T">
        ${fotoHtml}
      </div>
      <div class="legenda">Supervisor ${supervisor.supervisor}</div>
    </div>`;
}

function slideSupervisorResultadoReveal(supervisor) {
  const corpo = supervisor
    ? tabelaResultado(supervisor)
    : `<div class="resultado-vazio">Nenhuma equipe bateu os 4 pilares neste mês</div>`;
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Resultado")}
      <div class="resultado-subtitulo">Supervisor Destaque Foi........</div>
      <div class="resultado-corpo">${corpo}</div>
      <div class="resultado-onda"></div>
    </div></div>`;
}

function slideSupervisorDestaqueTabela(supervisor) {
  if (!supervisor) return "";
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Supervisor Destaque")}
      <div class="resultado-subtitulo">${supervisor.supervisor}</div>
      <div class="resultado-corpo">${tabelaResultado(supervisor)}${badgeSupervisor(supervisor)}</div>
      <div class="resultado-onda"></div>
    </div></div>`;
}

function slideSupervisorDestaqueEstrategia(supervisor) {
  if (!supervisor) return "";
  const alvo = `
    <div class="estrategia-alvo">
      <div class="anel-alvo anel-1"></div>
      <div class="anel-alvo anel-2"></div>
      <div class="anel-alvo anel-3"></div>
      <svg class="dardo" viewBox="0 0 100 30">
        <polygon points="0,15 70,8 70,22" fill="var(--accent)"/>
        <rect x="68" y="12" width="20" height="6" fill="#333"/>
        <polygon points="88,6 100,15 88,24" fill="#333"/>
      </svg>
    </div>`;
  return `
    <div class="slide resultado-onda-slide"><div class="resultado-onda-inner">
      ${resultadoCabecalho("Supervisor Destaque")}
      <div class="resultado-subtitulo">${supervisor.supervisor}</div>
      <div class="resultado-corpo">${badgeSupervisor(supervisor)}${alvo}</div>
      <div class="resultado-onda"></div>
      <div class="resultado-banner">Estratégia do Campeão</div>
    </div></div>`;
}

function slideDestaque(chave, titulo, eImagemRca) {
  const d = DADOS[chave];
  if (!d || !d.nome) return "";
  const foto = eImagemRca ? FOTOS_RCAS[normalizarNomeFoto(d.nome)] : FOTOS_SUPERVISORES[normalizarNomeFoto(d.nome)];
  const fotoHtml = foto
    ? `<img class="destaque-foto" src="${foto}" alt="${d.nome}">`
    : `<div class="destaque-foto-fallback">${iniciais(d.nome)}</div>`;
  return `
    <div class="slide">
      <div class="trofeu">🏆</div>
      <div class="eyebrow">${titulo}</div>
      <div class="destaque-card">
        ${fotoHtml}
        <div class="destaque-nome">${d.nome}</div>
        ${d.supervisor ? `<div class="destaque-sub">Equipe ${d.supervisor}</div>` : ""}
        ${d.motivo ? `<div class="destaque-motivo">${d.motivo}</div>` : ""}
      </div>
    </div>`;
}

let INDEX_DEPOIS_TIMES = 0;

function montarSlidesCompletos(chaveEscolhida) {
  const antesDosTimes = [
    slideCapa(),
    slideCronograma(),
    slideNovosColaboradores(),
    slideEvolucaoFaturamento(),
    slideEvolucaoOperacional(),
    // slideGvResumo() fora a pedido do Edmar (01/12/2026: "pode retirar esse slide"); a Evolução Anual segue com o GV
    slideResultado4PilaresCapa(),
  ].filter(Boolean);
  const blocosTimes = SUPERVISORES.flatMap(slidesBlocoSupervisor);
  // Onde a apresentação continua quando alguém sai do "modo equipe" pelo
  // botão avançar (em vez de "Painel completo") — pula direto pro que vem
  // depois de TODOS os times, sem passar pelos outros times de novo.
  INDEX_DEPOIS_TIMES = antesDosTimes.length + blocosTimes.length;

  // Se uma equipe foi escolhida (veio do modo equipe), as seções que
  // normalmente mostram um slide por supervisor (Recompra, Departamentos)
  // também obedecem a escolha — só a equipe clicada aparece, as outras não.
  const supervisoresParaListas = chaveEscolhida
    ? SUPERVISORES.filter(sup => sup.chave === chaveEscolhida)
    : SUPERVISORES;

  return [
    ...antesDosTimes,
    ...blocosTimes,
    slideComissaoThermo(),
    slideComissaoIndustrializado(),
    slidePositivacaoDiaRegras(),
    slideGanhadoresPositivacao("positivacao_dia15", "Ganhadores Dia 15"),
    slideGanhadoresPositivacao("positivacao_dia30", "Ganhadores Dia 30"),
    slideRecompraLegenda(),
    ...supervisoresParaListas.map(sup => slideRecompraEquipe(sup.chave, sup.nome)),
    slideDepartamentosCapa(),
    ...supervisoresParaListas.map(sup => slideEquipeDepartamentos(sup.chave, sup.nome)),
    ...LOGISTICA_SLIDES.map(slideLogisticaImagem),  // 01/12/2026: Logística (devoluções GYN), na ordem da pauta
    ...(chaveEscolhida ? [] : EXCELENCIA_SLIDES.map(slideExcelenciaImagem)),
    ...supervisoresParaListas.map(sup => slideExcelenciaEquipe(sup.chave, sup.nome)),
    chaveEscolhida ? "" : slideExcelenciaDesafios(),
    // 01/12/2026 (pedido do Edmar): depois do resultado de novembro, a soma Outubro + Novembro (sem mexer nos de cima)
    ...supervisoresParaListas.map(sup => slideExcelenciaEquipe(sup.chave, sup.nome, EXC_SOMA, excSomaTxt(), " · Out + Nov")),
    chaveEscolhida || !EXC_SOMA ? "" : slideExcelenciaDesafios(EXC_SOMA, excSomaTxt(), " · Out + Nov"),
    // ...slidesPropostaDigital(chaveEscolhida),  // fora a pedido do Edmar (01/12/2026: "retire a proposta digital")
    slideVendedorDestaqueCapa(),
    // 04/12/2026 (pedido do Edmar): destaque não ganha mais o jantar, só o troféu
    // slideJantarExclusivo(), slidePremioAmbiente(),
    slidePremioTrofeu("Vendedor Destaque"),
    slideResultadoDivisor(),
    slideResultadoReveal(DADOS.vendedor_destaque_auto),
    slideVendedorDestaqueTabela(DADOS.vendedor_destaque_auto),
    slideVendedorDestaqueEstrategia(DADOS.vendedor_destaque_auto),
    slideSupervisorDestaqueCapa(),
    // slideJantarExclusivo(), slidePremioAmbiente(),  (04/12/2026: só troféu)
    slidePremioTrofeu("Supervisor Destaque"),
    slideResultadoDivisor(),
    slideSupervisorResultadoReveal(DADOS.supervisor_destaque_auto),
    slideSupervisorDestaqueTabela(DADOS.supervisor_destaque_auto),
    slideSupervisorDestaqueEstrategia(DADOS.supervisor_destaque_auto),
    slideEncerramento(),
  ].filter(Boolean);
}

const dotsEl = document.getElementById("dots");
const counterEl = document.getElementById("counter");
const btnVoltarEl = document.getElementById("btnVoltarCompleto");
let SLIDES_COMPLETOS = null;
let slidesAtuais = [];
let atual = 0;
let emModoEquipe = false;

function ir(i) {
  if (i >= slidesAtuais.length) {
    if (emModoEquipe) continuarAposEquipe();
    return;
  }
  if (i < 0) return;
  slidesAtuais[atual].classList.remove("active");
  dotsEl.children[atual].classList.remove("active");
  atual = i;
  slidesAtuais[atual].classList.add("active");
  dotsEl.children[atual].classList.add("active");
  counterEl.textContent = `${atual + 1} / ${slidesAtuais.length}`;
  // iframes (painel de uso ao vivo) só carregam quando o slide aparece
  slidesAtuais[atual].querySelectorAll("iframe[data-src]").forEach(f => { if (!f.getAttribute("src")) f.src = f.dataset.src; });
}

function renderizarSlides(partesHtml) {
  document.getElementById("slides").innerHTML = partesHtml.join("");
  slidesAtuais = Array.from(document.querySelectorAll(".slide"));
  atual = 0;
  slidesAtuais[0].classList.add("active");
  dotsEl.innerHTML = slidesAtuais.map((_, i) => `<div class="dot ${i === 0 ? "active" : ""}" data-i="${i}"></div>`).join("");
  counterEl.textContent = `1 / ${slidesAtuais.length}`;
  window.scrollTo(0, 0);
}

let atualAntesDoModoEquipe = 0;
let equipeEscolhida = null;

function entrarModoEquipe(chave) {
  const sup = SUPERVISORES.find(s => s.chave === chave);
  if (!sup) return;
  atualAntesDoModoEquipe = atual;
  equipeEscolhida = chave;
  renderizarSlides(slidesBlocoSupervisor(sup));
  emModoEquipe = true;
  btnVoltarEl.classList.add("visivel");
}

// Botão "Painel completo": limpa a escolha de equipe (Recompra/Departamentos
// voltam a mostrar todo mundo) e retoma no mesmo slide de onde saiu.
function sairModoEquipe() {
  emModoEquipe = false;
  equipeEscolhida = null;
  SLIDES_COMPLETOS = montarSlidesCompletos(null);
  renderizarSlides(SLIDES_COMPLETOS);
  ir(atualAntesDoModoEquipe);
  btnVoltarEl.classList.remove("visivel");
}

// Seta "avançar" no último slide do time: continua a apresentação a partir
// de onde os times terminam (Comissão Thermo em diante), pulando os outros
// times — e as seções seguintes que também são por-supervisor (Recompra,
// Departamentos) ficam filtradas só na equipe escolhida.
function continuarAposEquipe() {
  emModoEquipe = false;
  SLIDES_COMPLETOS = montarSlidesCompletos(equipeEscolhida);
  renderizarSlides(SLIDES_COMPLETOS);
  ir(INDEX_DEPOIS_TIMES);
  // Continua visível: ainda estamos numa visão filtrada pra essa equipe.
}

function montar() {
  SLIDES_COMPLETOS = montarSlidesCompletos(null);
  renderizarSlides(SLIDES_COMPLETOS);

  document.getElementById("btnPrev").addEventListener("click", () => ir(atual - 1));
  document.getElementById("btnNext").addEventListener("click", () => ir(atual + 1));
  dotsEl.addEventListener("click", (e) => {
    const dot = e.target.closest(".dot");
    if (dot) ir(parseInt(dot.dataset.i));
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight" || e.key === " ") ir(atual + 1);
    if (e.key === "ArrowLeft") ir(atual - 1);
    if (e.key === "Escape") sairModoEquipe();
  });
  document.getElementById("slides").addEventListener("click", (e) => {
    const btn = e.target.closest(".emblema-clicavel");
    if (btn) entrarModoEquipe(btn.dataset.sup);
  });
  btnVoltarEl.addEventListener("click", sairModoEquipe);

  let touchX = null;
  document.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; });
  document.addEventListener("touchend", (e) => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    if (dx > 60) ir(atual - 1);
    if (dx < -60) ir(atual + 1);
    touchX = null;
  });
}

montar();
</script>
</body>
</html>
"""


def gerar_html(dados):
    html = TEMPLATE.replace("__DADOS_JSON__", json.dumps(dados, ensure_ascii=False))
    html = html.replace("__FOTOS_SUPERVISORES_JSON__", _FOTOS_SUPERVISORES_JSON)
    html = html.replace("__FOTOS_RCAS_JSON__", _FOTOS_RCAS_JSON)
    html = html.replace("__EMBLEMAS_JSON__", _EMBLEMAS_JSON)
    html = html.replace("__EXCELENCIA_SLIDES_JSON__", _EXCELENCIA_SLIDES_JSON)
    html = html.replace("__LOGISTICA_SLIDES_JSON__", _LOGISTICA_SLIDES_JSON)
    html = html.replace("__PROPOSTA_DIGITAL_JSON__", _PROPOSTA_DIGITAL_JSON)
    html = html.replace("__LOGO_URI__", _LOGO_URI)
    html = html.replace("__LOGO_FRIATO_URI__", _LOGO_FRIATO_URI)
    html = html.replace("__PRODUTOS_FRIATO_URI__", _PRODUTOS_FRIATO_URI)
    html = html.replace("__VENDEDOR_TROFEU_URI__", _VENDEDOR_TROFEU_URI)
    html = html.replace("__GRAMADO_URI__", _GRAMADO_URI)
    html = html.replace("__RESTAURANTE_INTERIOR_URI__", _RESTAURANTE_INTERIOR_URI)
    html = html.replace("__RESTAURANTE_BUFFET_URI__", _RESTAURANTE_BUFFET_URI)
    return html


if __name__ == "__main__":
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        dados = json.load(f)

    with open(CAMINHO_SAIDA, "w", encoding="utf-8") as f:
        f.write(gerar_html(dados))
    print(f"Painel gerado em: {CAMINHO_SAIDA}")
