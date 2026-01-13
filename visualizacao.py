import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- CONFIGURAÇÕES ---
ARQUIVO_DADOS = 'dataset_hatches_limpo.csv'
SUA_CARTA = 50000

# Configuração visual (Estilo "Data Science")
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

# 1. CARREGAMENTO
try:
    df = pd.read_csv(ARQUIVO_DADOS, sep=';')
    # Garante que a coluna booleana seja lida corretamente
    df['Eh_SP'] = df['Eh_SP'].astype(bool)
    print(f"Dados carregados: {len(df)} veículos.")
except FileNotFoundError:
    print("Erro: Arquivo não encontrado.")
    exit()

# --- GRÁFICO 1: DISTRIBUIÇÃO GEOGRÁFICA (Barra Horizontal) ---
plt.figure()
# Pega os 10 estados com mais anúncios
top_estados = df['Estado_Normalizado'].value_counts().head(10).index
dados_graf1 = df[df['Estado_Normalizado'].isin(top_estados)]

sns.countplot(
    data=dados_graf1, 
    y='Estado_Normalizado', 
    order=top_estados, 
    palette='viridis'
)

plt.title(f'Onde estão os carros? (Top 10 Locais)', fontsize=16, fontweight='bold')
plt.xlabel('Quantidade de Anúncios')
plt.ylabel('Estado / Local')
plt.tight_layout()
plt.savefig('grafico_1_geografia.png')
print("-> Salvo: grafico_1_geografia.png")


# --- GRÁFICO 2: PREÇO SP vs RESTO DO BRASIL (Boxplot) ---
plt.figure()

# Vamos comparar os preços por modelo, dividindo entre SP e Outros
sns.boxplot(
    data=df,
    x='Modelo',
    y='Preco',
    hue='Eh_SP', # Isso cria duas caixas: Azul (Outros) e Laranja (SP)
    palette={True: '#2ecc71', False: '#95a5a6'} # Verde para SP, Cinza para resto
)

plt.axhline(y=SUA_CARTA, color='red', linestyle='--', label='Sua Carta (50k)')
plt.title('Comparativo de Preço: São Paulo vs. Outros Estados', fontsize=16, fontweight='bold')
plt.ylabel('Preço (R$)')
plt.legend(title='É de São Paulo?')
plt.tight_layout()
plt.savefig('grafico_2_comparativo_sp.png')
print("-> Salvo: grafico_2_comparativo_sp.png")


# --- GRÁFICO 3: O RADAR DE OPORTUNIDADES (Apenas SP) ---
# Filtra apenas SP e remove preços absurdos para limpar o visual
df_sp = df[ (df['Eh_SP'] == True) & (df['Preco'] < 90000) & (df['Preco'] > 20000) ]

if not df_sp.empty:
    plt.figure()
    scatter = sns.scatterplot(
        data=df_sp,
        x='Km',
        y='Preco',
        hue='Modelo',
        style='Modelo',
        s=120,          # Bolinhas maiores
        alpha=0.7,      # Transparência
        palette='deep'
    )

    # Linha da carta
    plt.axhline(y=SUA_CARTA, color='red', linewidth=2, linestyle='--')
    plt.text(x=df_sp['Km'].max()*0.8, y=SUA_CARTA+1000, s="TETO DA CARTA (50k)", color='red', fontweight='bold')

    # Destaque da Área de Compra (Retângulo visual)
    # Desenha uma "caixa" imaginária onde estariam os melhores carros (Ex: < 60k km e < 50k reais)
    from matplotlib.patches import Rectangle
    ax = plt.gca()
    rect = Rectangle((0, 20000), 70000, 30000, linewidth=2, edgecolor='green', facecolor='none', linestyle=':')
    ax.add_patch(rect)
    plt.text(10000, 22000, "ZONA DE COMPRA IDEAL", color='green', fontweight='bold')

    plt.title(f'Radar de Oportunidades em SÃO PAULO ({len(df_sp)} veículos)', fontsize=16, fontweight='bold')
    plt.xlabel('Quilometragem')
    plt.ylabel('Preço (R$)')
    plt.tight_layout()
    plt.savefig('grafico_3_radar_sp.png')
    print("-> Salvo: grafico_3_radar_sp.png")
else:
    print("Aviso: Não há dados suficientes de SP para gerar o Gráfico 3.")

print("\nProcesso concluído! Verifique as imagens na pasta.")