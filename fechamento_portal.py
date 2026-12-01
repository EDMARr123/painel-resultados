r"""Fechamento do mês pelo PORTAL (app Pilares por Equipes), sem a SOMA nem os relatórios .xls.

Pedido do Edmar em 01/12/2026 (fechamento de novembro): "pega os resultados do portal, lá tem tudo".

O que faz:
1. Baixa do portal o mês fechado (manager-dashboard?mes=AAAA-MM) e as duas quinzenas do desafio de
   positivação (&desafio=<início>), filial 1, gerente 2.
2. Monta, no MESMO formato do painel_pilares/dados.json e totais_gerais.json, os arquivos
   fonte_portal/AAAA-MM/pilares.json e totais.json, com as regras da SOMA (aba SOMAR 4 PILARES):
     - pilares atingidos = positivação + margem + mix + tendência (>= 100%)
     - Industrializado: participação > 24,99% e margem > 17,99% -> 1% do vendido
     - Thermo: participação > 3% e margem > 15% -> 2% do vendido
     - Recompra: clientes com 1 pedido só / positivados < 20,01% -> R$ 150
     - Positivação dia 15 / dia 30: desafio do portal (bater a meta de positivação dentro da quinzena;
       quem perdeu a 1ª fica fora da 2ª, "refazer do dia 16 a 30") -> R$ 150 cada
3. Departamentos: o portal mede em R$ (meta x vendido por departamento), não em clientes por categoria como
   o RESULTADO.xlsx. Grava fonte_portal/AAAA-MM/departamentos.json com os departamentos do portal e o
   gerar_painel.py mostra o % da meta de cada um (dados.json: departamentos_fonte = "portal").
4. Roda o extrair_dados.py do Painel de Resultados apontando para esses arquivos e com o mês forçado
   (no dia 1º o extrator gravaria no mês do calendário). Não mexe na SOMA, no RESULTADO nem nos outros painéis.

Uso:  python fechamento_portal.py 2026-11 "Novembro 2026" [DD/MM/AAAA da reunião]
Depois: python gerar_painel.py ; python guardar_fechamento.py ; git push
"""
import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Drivers\PainelComercial")
sys.path.insert(0, AQUI)

MESES_PT = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

# departamentos do portal que entram nos slides de Departamentos (codepto, chave, rótulo) — os não-frango,
# no lugar das categorias do RESULTADO.xlsx (bacon, calabresa e frescais estão dentro de Industrializados)
DEPARTAMENTOS = [(3, "industrializado", "Industr. Friato"), (4, "ind_diversos", "Industr. Diversos"),
                 (6, "thermo", "Thermo"), (8, "bovino", "Bovino"), (10, "suino", "Suíno"),
                 (11, "batata", "Batata"), (12, "lacteos", "Lácteos"), (14, "vegetais", "Vegetais"),
                 (15, "paes", "Pães / Massas")]


def baixar(mes, desafio=""):
    import portal
    s = portal.sessao_app("pilares_por_equipes")
    extra = f"&mes={mes}" + (f"&desafio={desafio}" if desafio else "")
    r = s.get(f"{portal.BASE}/pilares/api/manager-dashboard?v={int(time.time() * 1000)}{extra}", timeout=180,
              headers={"Accept": "application/json", "X-Filial": "1", "X-Gerente": "2"})
    r.raise_for_status()
    return r.json()


def nome_curto(nome):
    return " ".join(str(nome).split(" - ")[0].split())


def estrategico(s, cod):
    return next((e for e in s.get("strategic") or [] if int(e.get("codepto") or 0) == cod), {}) or {}


def montar(d, quinzenas):
    sup_de = {}
    margem_sup = {}
    for sp in d["supervisors"]:
        chave = str(sp["nome"]).split()[0].upper()
        sm = sp.get("summary") or {}
        margem_sup[chave] = (sm.get("profit") / sm["marginBase"] * 100) if sm.get("marginBase") else None
        for x in sp["sellers"]:
            sup_de[str(x["rca"])] = chave

    def janela(rca, n):
        if n >= len(quinzenas):
            return None
        return next((x for x in quinzenas[n]["sellers"] if str(x["rca"]) == rca), None)

    rcas, deptos = [], []
    for s in d["sellers"]:
        rca = str(s["rca"])
        if rca not in sup_de or not s.get("finMeta"):
            continue  # sem meta de financeiro (ex.: 823 Vicctor Emanuel, prospector) não entra no fechamento
        p = {k: {"meta": s.get(k + "Meta") or 0, "real": s.get(k + "Real") or 0, "pct": s.get(k + "Pct") or 0}
             for k in ("pos", "margin", "mix", "fin")}
        tend_pct = s.get("trendPct") if s.get("trendPct") is not None else p["fin"]["pct"]
        atingidos = sum(1 for v in (p["pos"]["pct"], p["margin"]["pct"], p["mix"]["pct"], tend_pct) if (v or 0) >= 1)
        ind, ter = estrategico(s, 3), estrategico(s, 6)
        ind_part, ind_marg = ind.get("share") or 0, (ind.get("margin") or 0) / 100
        ter_part, ter_marg = ter.get("share") or 0, (ter.get("margin") or 0) / 100
        pos_real = s.get("posReal") or 0
        recompra = (s.get("oneOrder") or 0) / pos_real if pos_real else 0

        def desafio(n):
            v = janela(rca, n)
            if not v:
                return {"resultado": 0, "premio": 0}
            meta = v.get("posMeta") or 0
            real = v.get("posReal") if v.get("posRealJanela") is None else v.get("posRealJanela")
            bateu = meta > 0 and not v.get("desafioPerdidoEm") and (real or 0) >= meta
            return {"resultado": real or 0, "premio": 150 if bateu else 0}

        rcas.append({
            "codigo": rca, "nome": nome_curto(s["name"]), "rota": "", "supervisor": sup_de[rca],
            "pilares": {"positivacao": p["pos"], "margem": p["margin"], "mix": p["mix"], "financeiro": p["fin"]},
            "pilares_atingidos": atingidos,
            "tendencia": {"pct": tend_pct, "projetado": s.get("trend") or p["fin"]["real"], "meta": p["fin"]["meta"], "meta_dia": 0},
            "peso": {"meta": s.get("weightMeta") or 0, "real": s.get("weightReal") or 0, "meta_dia": 0,
                     "tendencia": (s.get("weightReal") or 0) - (s.get("weightMeta") or 0),
                     "preco_medio": s.get("avgPrice") or 0, "pct": s.get("weightPct") or 0},
            "industrializado": {"meta": p["fin"]["meta"] * 0.25, "real": ind.get("real") or 0,
                                "participacao_pct": ind_part, "margem_pct": ind_marg,
                                "premio": (ind.get("real") or 0) * 0.01 if ind_part > 0.2499 and ind_marg > 0.1799 else 0},
            "thermo": {"meta": p["fin"]["meta"] * 0.03, "real": ter.get("real") or 0,
                       "participacao_pct": ter_part, "margem_pct": ter_marg,
                       "premio": (ter.get("real") or 0) * 0.02 if ter_part > 0.03 and ter_marg > 0.15 else 0},
            "recompra_pct": recompra, "recompra_contagem": s.get("oneOrder") or 0,
            "recompra_premio": 150 if pos_real and recompra < 0.2001 else 0,
            "media_pedidos": 0,
            "sku": {"meta": s.get("skuMeta") or 0, "real": s.get("skuReal") or 0},
            "positivacao_dia15": desafio(0), "positivacao_dia30": desafio(1),
            "margem_supervisor": margem_sup.get(sup_de[rca]),
        })
        cats = {}
        for cod, chave, rotulo in DEPARTAMENTOS:
            e = estrategico(s, cod)
            meta, real = e.get("meta") or 0, e.get("real") or 0
            cats[chave] = {"label": rotulo, "meta": meta, "real": real, "bateu": bool(meta) and real >= meta}
        atingidas = sum(1 for c in cats.values() if c["bateu"])
        com_meta = sum(1 for c in cats.values() if c["meta"])
        deptos.append({"codigo": rca, "nome": nome_curto(s["name"]), "rota": "", "supervisor": sup_de[rca],
                       "categorias": cats, "categorias_atingidas": atingidas, "total_categorias": com_meta,
                       "bateu": bool(com_meta) and atingidas == com_meta})

    sm = d["summary"]
    totais = {
        "margem": {"meta": (sm.get("marginMeta") or 0) / 100,
                   "real": (sm.get("profit") / sm["marginBase"]) if sm.get("marginBase") else None},
        "mix": {"meta": (sm.get("mixMeta") or 0) / 100, "real": (sm.get("mixReal") or 0) / 100},
        "meta_clientes": sm.get("posMeta"), "realizado_clientes": sm.get("posReal"),
        "nao_comprou": (sm.get("posMeta") or 0) - (sm.get("posReal") or 0),
        "recompra_pct": (sm.get("oneOrder") or 0) / sm["posReal"] if sm.get("posReal") else 0,
        "peso": {"meta": sm.get("weightMeta"), "real": sm.get("weightReal"), "tendencia": sm.get("weightPct"), "pct": sm.get("weightPct")},
        "preco_medio": {"meta": (sm.get("finMeta") / sm["weightMeta"]) if sm.get("weightMeta") else None,
                        "real": sm.get("avgPrice"),
                        "pct": (sm.get("avgPrice") / (sm["finMeta"] / sm["weightMeta"])) if sm.get("weightMeta") and sm.get("finMeta") else None},
        "financeiro": {"meta": sm.get("finMeta"), "real": sm.get("finReal"), "pct": sm.get("finPct")},
    }
    return rcas, deptos, totais


PASTA_PLACAR = os.path.join(os.path.dirname(AQUI), "placar_excelencia")
MESES_ARQ = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
             "novembro", "dezembro"]


def excelencia_soma(atual):
    """01/12/2026 (pedido do Edmar): soma da Campanha Excelência dos meses fechados anteriores
    (placar_excelencia/resultado_<mês>_fechado.json) + o mês do fechamento, no mesmo formato do resultado.json,
    para os slides "· Out + Nov" depois dos de novembro. Mesma conta do botão "Out + Nov" do placar: cada equipe
    soma os vendedores que teve em cada mês; meta da equipe = soma das metas."""
    if not atual:
        return None
    ini_atual = atual["periodo"][:10]
    mes_atual = int(ini_atual[3:5])
    meses = []
    for i, nome in enumerate(MESES_ARQ, 1):
        arq = os.path.join(PASTA_PLACAR, f"resultado_{nome}_fechado.json")
        if i < mes_atual and os.path.exists(arq):
            r = json.load(open(arq, encoding="utf-8"))
            if r["periodo"][6:10] == ini_atual[6:10]:
                meses.append((i, r))
    if not meses:
        return None
    meses.append((mes_atual, atual))
    equipes, metas = {}, {}
    for _, r in meses:
        for sup, lista in r["equipes"].items():
            dest = equipes.setdefault(sup, {})
            for v in lista:
                x = dest.setdefault(v["cod"], {"cod": v["cod"], "nome": v["nome"], "pts": 0, "pos": 0, "peso": 0})
                x["pts"] += v.get("pts") or 0
                x["pos"] += v.get("pos") or 0
                x["peso"] += v.get("peso") or 0
                x["nome"] = v["nome"]
        for sup, m in (r.get("meta_sup") or {}).items():
            metas[sup] = metas.get(sup, 0) + (m or 0)
    totais = sorted(({"sup": s, "pts": sum(v["pts"] for v in d.values()), "pos": sum(v["pos"] for v in d.values()),
                      "peso": sum(v["peso"] for v in d.values()), "n": len(d)} for s, d in equipes.items()),
                    key=lambda t: -t["pts"])
    nomes = " + ".join(MESES_PT[i - 1] for i, _ in meses)
    return {"titulo": nomes, "periodo": meses[0][1]["periodo"][:10] + " a " + atual["periodo"][-10:], "fechado": True,
            "meta_kg": sum(r.get("meta_kg") or 0 for _, r in meses), "peso_total": sum(r.get("peso_total") or 0 for _, r in meses),
            "meta_sup": metas, "duelos": atual.get("duelos"),
            "equipes": {s: list(d.values()) for s, d in equipes.items()}, "totais": totais}


CAMINHO_SOMA = r"C:\Users\edmar\Desktop\CONTAR 4 PILARES\SOMA NAO SALVA ENCIMA.xlsx"


def premios_da_soma(rcas, mes):
    """01/12/2026: quando o Edmar exporta os relatórios do mês fechado, a SOMA (aba SOMAR 4 PILARES) recalcula os
    prêmios com a margem por departamento do WinThor (INDUSTRIALIZADO.xls / THERMOPROCESSADO.xls), o 8110 (recompra)
    e o 1464-DIA 15 / 8110-DIA 30. Esses são os prêmios oficiais: substituem os do portal (a margem do departamento
    no portal difere — ex.: Fabiano 12,98% x 18,54%). Só usa a SOMA se ela foi salva depois do fim do mês e está com
    os dias fechados (F4 = F5)."""
    import datetime
    import openpyxl
    if not os.path.exists(CAMINHO_SOMA):
        return "SOMA não encontrada: prêmios do portal"
    ano, m = int(mes[:4]), int(mes[5:7])
    fim = datetime.date(ano + (m == 12), m % 12 + 1, 1)
    if datetime.date.fromtimestamp(os.path.getmtime(CAMINHO_SOMA)) < fim:
        return "SOMA salva antes do fim do mês: prêmios do portal"
    ws = openpyxl.load_workbook(CAMINHO_SOMA, read_only=True, data_only=True)["SOMAR 4 PILARES"]
    if ws["F4"].value != ws["F5"].value:
        return f"SOMA com dias abertos ({ws['F5'].value} de {ws['F4'].value}): prêmios do portal"
    L = {k: openpyxl.utils.column_index_from_string(k) - 1 for k in
         ("C", "AJ", "AK", "AL", "AP", "AQ", "AR", "AT", "AU", "AW", "AX", "AZ", "BA", "BC", "BJ", "BL")}
    num = lambda v: v if isinstance(v, (int, float)) else 0
    soma = {}
    for row in ws.iter_rows(min_row=9, max_row=90, values_only=True):
        if isinstance(row[L["C"]], (int, float)):
            soma[str(int(row[L["C"]]))] = {k: num(row[i]) for k, i in L.items()}
    usados = 0
    for r in rcas:
        s = soma.get(r["codigo"])
        if not s:
            continue
        usados += 1
        r["industrializado"].update(real=s["AJ"], participacao_pct=s["AK"], margem_pct=s["AL"], premio=s["BJ"])
        r["thermo"].update(real=s["AP"], participacao_pct=s["AQ"], margem_pct=s["AR"], premio=s["BL"])
        r["recompra_contagem"], r["recompra_pct"], r["recompra_premio"] = s["AZ"], s["BA"], s["BC"]
        r["positivacao_dia15"] = {"resultado": s["AT"], "premio": s["AU"]}
        if s["AW"]:  # 8110-DIA 30 no formato errado (lista de pedidos) dá 0 na SOMA: aí fica o desafio do portal
            r["positivacao_dia30"] = {"resultado": s["AW"], "premio": s["AX"]}
    return f"prêmios da SOMA (salva {datetime.datetime.fromtimestamp(os.path.getmtime(CAMINHO_SOMA)):%d/%m %H:%M}) em {usados} vendedores"


PASTA_ACOMPANHA = r"C:\Users\edmar\Desktop\ACOMPANHA RESULTADO"
RELATORIO_CATEGORIA = {"bacon": "1464-BACON.xls", "bovino": "1464-BOVINO.xls", "batata": "1464-BATATA.xls",
                       "suino": "1464-SUINO.xls", "calabresa": "1464-SEÇÃO CALABRESA.xls", "paes": "1464- PAES.xls",
                       "frescais": "1464-FRESCAIS.xls", "vegetais": "1464-VEGETAIS.xls", "lacteos": "1464-LACTIOS.xls",
                       "thermo": "1464-THERMO PROCESSADOS.xls"}


def departamentos_do_resultado(mes, rcas_fech):
    """01/12/2026: com os 1464 de departamento do mês fechado exportados e a RESULTADO.xlsx salva depois do fim do
    mês (dias D2 = D3), os slides de Departamentos voltam ao formato oficial (clientes por categoria x mínimo, com as
    metas que cada vendedor mandou pelo Performance — igual ao fechamento de outubro). Só os RCAs do fechamento; quem
    não está na RESULTADO (ex.: 810, que entrou no lugar do 796) é lido direto dos 1464 (coluna D), com o mínimo do
    bloco do supervisor. Devolve None para ficar com os departamentos do portal."""
    import copy
    import datetime
    import openpyxl
    import xlrd
    pasta_dep = os.path.join(os.path.dirname(AQUI), "painel_departamentos")
    sys.path.insert(0, pasta_dep)
    import extrair_dados as ed_dep  # noqa: E402  (o do painel_departamentos; o do resultados já foi importado? não: este roda antes)
    caminho = ed_dep.CAMINHO_RESULTADO
    ano, m = int(mes[:4]), int(mes[5:7])
    fim = datetime.date(ano + (m == 12), m % 12 + 1, 1)
    if datetime.date.fromtimestamp(os.path.getmtime(caminho)) < fim:
        return None, "RESULTADO salva antes do fim do mês: departamentos do portal"
    ws = openpyxl.load_workbook(caminho, read_only=True, data_only=True)["MES ATUAL"]
    if ws["D2"].value != ws["D3"].value:
        return None, f"RESULTADO com dias abertos ({ws['D3'].value} de {ws['D2'].value}): departamentos do portal"
    velhos = [f for f in RELATORIO_CATEGORIA.values()
              if datetime.date.fromtimestamp(os.path.getmtime(os.path.join(PASTA_ACOMPANHA, f))) < fim]
    if velhos:
        return None, f"relatórios de departamento do mês anterior ({', '.join(velhos)}): departamentos do portal"
    cwd = os.getcwd()
    os.chdir(pasta_dep)
    try:
        dep = ed_dep.extrair()
        minimos = {}
        for r in dep:  # mínimo do bloco de cada supervisor (antes das metas do Performance)
            minimos.setdefault(r["supervisor"], {k: c["meta"] for k, c in r["categorias"].items()})
        no_fech = {r["codigo"]: r for r in rcas_fech}
        dep = [r for r in dep if r["codigo"] in no_fech]
        faltam = [r for c, r in no_fech.items() if c not in {d["codigo"] for d in dep}]
        if faltam:
            colD = {}
            for chave, arq in RELATORIO_CATEGORIA.items():
                s = xlrd.open_workbook(os.path.join(PASTA_ACOMPANHA, arq)).sheet_by_index(0)
                colD[chave] = {str(int(s.cell_value(i, 0))): s.cell_value(i, 3) for i in range(s.nrows)
                               if isinstance(s.cell_value(i, 0), float)}
            modelo = dep[0]["categorias"]
            for r in faltam:
                mins = minimos.get(r["supervisor"], {})
                cats = {k: {"label": modelo[k]["label"], "meta": mins.get(k, 0), "real": colD[k].get(r["codigo"], 0) or 0}
                        for k in modelo}
                for c in cats.values():
                    c["bateu"] = c["real"] >= c["meta"] if c["meta"] else False
                ating = sum(c["bateu"] for c in cats.values())
                dep.append({"codigo": r["codigo"], "nome": r["nome"], "rota": "", "supervisor": r["supervisor"],
                            "categorias": cats, "categorias_atingidas": ating, "total_categorias": len(cats),
                            "bateu": ating == len(cats), "media_pedidos_atual": dep[0].get("media_pedidos_atual", 0),
                            "posit_atual": 0})
        ed_dep.aplicar_metas_enviadas(dep)
    finally:
        os.chdir(cwd)
        sys.path.remove(pasta_dep)
        sys.modules.pop("extrair_dados", None)  # o extrair_dados do resultados tem o mesmo nome
    return dep, f"departamentos da RESULTADO (salva {datetime.datetime.fromtimestamp(os.path.getmtime(caminho)):%d/%m %H:%M}): {len(dep)} RCAs" + (f", {len(faltam)} lidos direto dos 1464" if faltam else "")


def main():
    mes = sys.argv[1] if len(sys.argv) > 1 else "2026-11"
    titulo = sys.argv[2] if len(sys.argv) > 2 else f"{MESES_PT[int(mes[5:7]) - 1]} {mes[:4]}"
    data_reuniao = sys.argv[3] if len(sys.argv) > 3 else ""
    pasta = os.path.join(AQUI, "fonte_portal", mes)
    os.makedirs(pasta, exist_ok=True)

    d = baixar(mes)
    quinzenas = [baixar(mes, q["inicio"]) for q in (d.get("desafios") or [])[:2]]
    json.dump({"mes": d, "quinzenas": quinzenas}, open(os.path.join(pasta, "portal.json"), "w", encoding="utf-8"), ensure_ascii=False)
    rcas, deptos, totais = montar(d, quinzenas)
    print(premios_da_soma(rcas, mes))
    # 01/12/2026: prêmio tirado a pedido do Edmar no mês (config_mes.json "fora_premio": {"mes", "industrializado": [...]})
    cfg0 = json.load(open(os.path.join(AQUI, "config_mes.json"), encoding="utf-8"))
    fora = cfg0.get("fora_premio") if (cfg0.get("fora_premio") or {}).get("mes") == mes else {}
    fora_ind = [str(c) for c in (fora or {}).get("industrializado", [])]
    for r in rcas:
        if r["codigo"] in fora_ind:
            r["industrializado"]["premio"] = 0
    if fora_ind:
        print("prêmio de Industrializado tirado (pedido do Edmar):", fora_ind)
    dep_res, msg = departamentos_do_resultado(mes, rcas)
    print(msg)
    if dep_res:
        deptos = dep_res
    for nome, obj in (("pilares.json", rcas), ("departamentos.json", deptos), ("totais.json", totais)):
        json.dump(obj, open(os.path.join(pasta, nome), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"portal {d.get('dataInicial')} a {d.get('dataFinal')} (gerado {d.get('generatedAt')}): {len(rcas)} vendedores")

    cfg_caminho = os.path.join(AQUI, "config_mes.json")
    cfg = json.load(open(cfg_caminho, encoding="utf-8"))
    cfg["mes"] = titulo
    if data_reuniao:
        cfg["data_reuniao"] = data_reuniao
    json.dump(cfg, open(cfg_caminho, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    import extrair_dados as ex
    ex.CAMINHO_PILARES = os.path.join(pasta, "pilares.json")
    ex.CAMINHO_TOTAIS_GERENTE = os.path.join(pasta, "totais.json")
    ex.CAMINHO_DEPARTAMENTOS = os.path.join(pasta, "departamentos.json")
    nome_mes = MESES_PT[int(mes[5:7]) - 1]
    ex._mes_vigente = lambda: nome_mes  # no dia 1º o extrator gravaria no mês do calendário
    _gerente_original = ex._dados_painel_gerente

    # 01/12/2026: a Evolução Anual usa o resultado GV EDMAR (todas as equipes + Telemarketing), como em outubro.
    # Vem do config_mes.json "gv" (do print 111 do GV + metas do 3309), que o Edmar confere na tabela dele;
    # sem ele, o total do gerente no portal (sem o Telemarketing).
    gv = cfg.get("gv") if (cfg.get("gv") or {}).get("mes") == mes else None

    def _gerente_portal():
        g = _gerente_original()
        g["meta_financeiro"], g["real_financeiro"] = totais["financeiro"]["meta"], totais["financeiro"]["real"]
        if gv:
            g.update(meta_financeiro=gv["meta_financeiro"], real_financeiro=gv["faturamento"], margem_pct=gv["margem"],
                     cli_atendidos=gv["positivacao"], peso=gv["peso"], preco_medio=gv["preco_medio"])
        return g
    ex._dados_painel_gerente = _gerente_portal
    ex.main()

    saida = json.load(open(ex.CAMINHO_SAIDA, encoding="utf-8"))
    if dep_res:  # formato oficial (clientes por categoria) — slide antigo
        saida.pop("departamentos_fonte", None)
        saida.pop("departamentos_categorias", None)
    else:
        saida["departamentos_fonte"] = "portal"
        saida["departamentos_categorias"] = [[chave, rotulo] for _, chave, rotulo in DEPARTAMENTOS]
    # 01/12/2026: slide de equipe com os números da supervisão no portal (= 3309 SUP): margem e mix ponderados pela
    # venda, não a média simples dos vendedores (Flaviane: mix 2,55 = 101,5% no portal x 2,51 = 99,9% na média)
    equipes = {}
    for sp in d["supervisors"]:
        s = sp.get("summary") or {}
        equipes[str(sp["nome"]).split()[0].upper()] = {
            "financeiro": {"meta": s.get("finMeta") or 0, "real": s.get("finReal") or 0},
            "margem": {"meta": s.get("marginMeta") or 0, "real": (s["profit"] / s["marginBase"] * 100) if s.get("marginBase") else 0},
            "mix": {"meta": s.get("mixMeta") or 0, "real": s.get("mixReal") or 0},
            "positivacao": {"meta": s.get("posMeta") or 0, "real": s.get("posReal") or 0},
        }
    saida["equipes_portal"] = equipes
    saida["gv"] = gv  # quadro "GV EDMAR GOIÂNIA" (slideGvResumo)
    saida["fora_premio_industrializado"] = fora_ind  # slideComissaoIndustrializado não mostra esses
    saida["excelencia_soma"] = excelencia_soma(saida.get("excelencia"))
    saida["data_reuniao"] = cfg.get("data_reuniao", "")
    saida["fonte"] = f"Portal T&T · Pilares por Equipes · {d.get('dataInicial')} a {d.get('dataFinal')}"
    json.dump(saida, open(ex.CAMINHO_SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("dados.json do Painel de Resultados pronto com", titulo)


if __name__ == "__main__":
    main()
