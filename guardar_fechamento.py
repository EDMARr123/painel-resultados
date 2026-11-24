r"""Guarda o fechamento do mês (Painel de Resultados) num histórico permanente. Pedido do Edmar em 23/11/2026.

O painel.html / dados.json da raiz mudam todo mês (o link .../painel-resultados/painel mostra só o último fechamento).
Este script copia o fechamento atual para historico/AAAA-MM/ (dados.json + painel.html) e atualiza historico/indice.json.
Depois do git push ficam fixos:
  https://edmarr123.github.io/painel-resultados/historico/AAAA-MM/painel.html   (a apresentação daquele mês)
  https://edmarr123.github.io/painel-resultados/historico/AAAA-MM/dados.json    (o Robô WhatsApp lê daqui)

Uso:  python guardar_fechamento.py        (mês vem do config_mes.json, ex.: "Outubro 2026")
Rodar a cada fechamento, DEPOIS de gerar o painel do mês e ANTES de começar o do mês seguinte.
"""
import datetime
import json
import os
import shutil
import unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))
HIST = os.path.join(BASE, 'historico')
MESES = ['janeiro', 'fevereiro', 'marco', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
         'novembro', 'dezembro']


def _norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')


def main():
    dados = json.load(open(os.path.join(BASE, 'dados.json'), encoding='utf-8'))
    nome = dados.get('mes') or json.load(open(os.path.join(BASE, 'config_mes.json'), encoding='utf-8'))['mes']
    partes = _norm(nome).split()
    mes = MESES.index(partes[0]) + 1
    ano = int(partes[1])
    chave = f'{ano}-{mes:02d}'
    pasta = os.path.join(HIST, chave)
    os.makedirs(pasta, exist_ok=True)
    shutil.copy2(os.path.join(BASE, 'dados.json'), os.path.join(pasta, 'dados.json'))
    shutil.copy2(os.path.join(BASE, 'painel.html'), os.path.join(pasta, 'painel.html'))
    caminho_indice = os.path.join(HIST, 'indice.json')
    indice = json.load(open(caminho_indice, encoding='utf-8')) if os.path.exists(caminho_indice) else {'meses': []}
    indice['meses'] = [m for m in indice['meses'] if m['mes'] != chave] + [{
        'mes': chave, 'nome': nome, 'dados': f'{chave}/dados.json', 'painel': f'{chave}/painel.html',
        'guardado_em': datetime.datetime.now().isoformat(timespec='minutes')}]
    indice['meses'].sort(key=lambda m: m['mes'])
    indice['_comentario'] = ('Fechamentos mensais guardados pelo guardar_fechamento.py (Painel de Resultados). '
                             'Cada mês fica em historico/AAAA-MM/.')
    json.dump(indice, open(caminho_indice, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'fechamento de {nome} guardado em historico/{chave}/ ; meses no histórico: '
          + ', '.join(m['mes'] for m in indice['meses']))


if __name__ == '__main__':
    main()
