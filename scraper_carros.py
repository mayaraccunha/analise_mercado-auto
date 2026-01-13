import time
import random
import requests
import pandas as pd
from bs4 import BeautifulSoup
import re
from typing import Dict, Optional

# --- CONFIGURAÇÕES ---
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
    'Referer': 'https://www.mercadolivre.com.br/'
}

MODELOS_HATCH = [
    'peugeot-208', 'chevrolet-onix', 'hyundai-hb20',
    'volkswagen-fox', 'volkswagen-gol', 'honda-fit',
    'toyota-etios', 'nissan-march', 'nissan-tiida',
    'renault-sandero'

]

ARQUIVO_SAIDA = 'dataset_hatches_massivo.csv'

# Quantas páginas de 48 itens você quer raspar por modelo?
# 10 páginas = aprox 480 carros por modelo.
MAX_PAGINAS = 15 

def buscar_html(url: str) -> Optional[BeautifulSoup]:
    # Tentativa de reconexão automática em caso de erro
    tentativas = 3
    for i in range(tentativas):
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                return BeautifulSoup(response.content, 'html.parser')
            elif response.status_code == 404:
                return None # Página não existe
            else:
                print(f"   Erro {response.status_code}. Tentando novamente ({i+1}/{tentativas})...")
                time.sleep(2)
        except Exception as e:
            print(f"   Erro de conexão: {e}")
            time.sleep(2)
    return None

def extrair_dados_anuncio(anuncio, modelo: str) -> Optional[Dict]:
    try:
        texto_completo = anuncio.get_text(separator=' ', strip=True).lower()

        # TÍTULO
        titulo = 'Sem Título'
        titulo_tag = anuncio.find(['h2', 'h3'])
        if titulo_tag: titulo = titulo_tag.text.strip()
        
        # PREÇO
        preco = 0.0
        preco_tag = anuncio.find('span', class_='andes-money-amount__fraction')
        if preco_tag:
            try:
                preco = float(preco_tag.text.replace('.', '').replace(',', '.'))
            except: pass

        # LINK
        link = ''
        link_tag = anuncio.find('a', href=True)
        if link_tag: link = link_tag['href']

        # LOCALIZAÇÃO
        localizacao = 'Brasil'
        local_tag = anuncio.find('span', class_='ui-search-item__location') or \
                    anuncio.find('span', class_='poly-component__location')
        if local_tag: localizacao = local_tag.text.strip()

        # ANO (Regex 4 digitos 19xx ou 20xx)
        ano = 'N/A'
        match_ano = re.search(r'\b(19|20)\d{2}\b', texto_completo)
        if match_ano: ano = match_ano.group(0)

        # KM (Regex numero + km)
        km = 'N/A'
        match_km = re.search(r'(\d{1,3}(?:\.\d{3})*|\d+)\s?km', texto_completo)
        if match_km: km = match_km.group(1).replace('.', '')

        return {
            'Modelo': modelo,
            'Titulo': titulo,
            'Preco': preco,
            'Ano': ano,
            'Km': km,
            'Localizacao': localizacao,
            'Link': link
        }
    except:
        return None

def main():
    print(f"--- INICIANDO COLETA MASSIVA (Via URL) ---\n")
    lista_dados_geral = []

    for modelo in MODELOS_HATCH:
        print(f"> Iniciando: {modelo.upper()}")
        
        # Loop Matemático: 1, 49, 97, 145...
        # range(inicio, fim, passo)
        for i in range(1, (MAX_PAGINAS * 48), 48):
            
            # Monta a URL matematicamente
            if i == 1:
                url = f"https://lista.mercadolivre.com.br/veiculos/{modelo}_NoIndex_True"
            else:
                url = f"https://lista.mercadolivre.com.br/veiculos/{modelo}_Desde_{i}_NoIndex_True"

            print(f"  -> Lendo itens a partir do {i}...")
            
            soup = buscar_html(url)
            if not soup:
                print("     Página vazia ou erro. Pulando para próximo modelo.")
                break

            # Busca Cards
            cards = soup.find_all('li', class_='ui-search-layout__item')
            if not cards: cards = soup.find_all('div', class_='ui-search-result__wrapper')
            if not cards: cards = soup.find_all('div', class_='poly-card__content')

            # Se não achou cards, chegamos ao fim da lista desse carro
            if len(cards) == 0:
                print("     Fim dos resultados para este modelo.")
                break
            
            print(f"     Encontrados {len(cards)} anúncios nesta página.")

            for card in cards:
                dado = extrair_dados_anuncio(card, modelo)
                if dado:
                    lista_dados_geral.append(dado)
            
            # Pausa de segurança para não ser bloqueado (importante!)
            time.sleep(random.uniform(2, 4))
        
        print("-" * 30)

    # Salvamento
    if lista_dados_geral:
        df = pd.DataFrame(lista_dados_geral)
        # Remove duplicatas baseadas no Link
        df.drop_duplicates(subset=['Link'], inplace=True)
        
        df.to_csv(ARQUIVO_SAIDA, index=False, sep=';', encoding='utf-8-sig')
        print(f"\nSUCESSO TOTAL!")
        print(f"Arquivo: {ARQUIVO_SAIDA}")
        print(f"Total de anúncios únicos capturados: {len(df)}")
        
        # Mostra quantos de cada modelo pegou
        print("\nContagem por modelo:")
        print(df['Modelo'].value_counts())
    else:
        print("Nenhum dado coletado.")

if __name__ == "__main__":
    main()