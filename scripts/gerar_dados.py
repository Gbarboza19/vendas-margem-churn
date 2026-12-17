import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2025)
PASTA = Path(__file__).resolve().parent.parent / "dados"
PASTA.mkdir(exist_ok=True)
INICIO = date(2024, 1, 1)
FIM = date(2025, 12, 31)

ESTADOS = {
    "SP": ("São Paulo", 40), "RJ": ("Rio de Janeiro", 16), "MG": ("Minas Gerais", 14),
    "PR": ("Paraná", 9), "RS": ("Rio Grande do Sul", 8), "BA": ("Bahia", 7), "PE": ("Pernambuco", 6),
}
CATEGORIAS = {
    "Eletrônicos": ([("Fone Bluetooth", 189.9, 0.66), ("Caixa de Som", 249.9, 0.68), ("Smartwatch", 399.9, 0.70),
                     ("Carregador Rápido", 89.9, 0.58), ("Teclado sem Fio", 159.9, 0.64), ("Webcam", 219.9, 0.67)], 0.07),
    "Moda": ([("Camiseta Básica", 59.9, 0.38), ("Calça Jeans", 149.9, 0.42), ("Tênis Casual", 229.9, 0.46),
              ("Jaqueta", 259.9, 0.44), ("Vestido", 169.9, 0.40), ("Moletom", 139.9, 0.41)], 0.19),
    "Casa": ([("Jogo de Panelas", 299.9, 0.55), ("Luminária", 99.9, 0.48), ("Jogo de Cama", 179.9, 0.50),
              ("Organizador", 49.9, 0.45), ("Cafeteira", 259.9, 0.60), ("Tapete", 139.9, 0.47)], 0.05),
    "Beleza": ([("Kit Skincare", 129.9, 0.35), ("Perfume", 199.9, 0.45), ("Secador", 179.9, 0.57),
                ("Hidratante", 44.9, 0.33), ("Protetor Solar", 54.9, 0.40), ("Escova Modeladora", 149.9, 0.56)], 0.03),
}
CANAIS = {"Site": 45, "App": 30, "Marketplace": 25}
DESCONTO_CANAL = {"Site": [0, 0, 0, 5, 10], "App": [0, 0, 5, 10, 10], "Marketplace": [5, 10, 15, 15, 20]}
SAZONALIDADE = [0.85, 0.80, 0.92, 0.95, 1.12, 1.00, 0.95, 1.02, 0.97, 1.05, 1.60, 1.40]
PLANOS = {"Básico": (29.9, 50, 0.085), "Plus": (49.9, 35, 0.05), "Premium": (89.9, 15, 0.028)}


def sortear(opcoes):
    return random.choices(list(opcoes), weights=list(opcoes.values()))[0]


def br(valor):
    return f"{valor:.2f}".replace(".", ",")


def data_br(dia):
    return dia.strftime("%d/%m/%Y")


def baguncar(texto, chance=0.12):
    if random.random() > chance:
        return texto
    return random.choice([texto.upper(), texto.lower(), f" {texto} "])


def somar_meses(dia, meses):
    total = dia.year * 12 + dia.month - 1 + meses
    return date(total // 12, total % 12 + 1, min(dia.day, 28))


def salvar(nome, colunas, linhas):
    with open(PASTA / nome, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(colunas)
        escritor.writerows(linhas)


def gerar_produtos():
    produtos = []
    for categoria, (itens, devolucao) in CATEGORIAS.items():
        for nome, preco, custo in itens:
            produtos.append({"id": f"P{len(produtos) + 1:03d}", "nome": nome, "categoria": categoria,
                             "preco": preco, "custo": round(preco * custo, 2), "devolucao": devolucao})
    salvar("produtos.csv", ["produto_id", "produto", "categoria", "custo_unitario"],
           [[p["id"], p["nome"], p["categoria"], br(p["custo"])] for p in produtos])
    return produtos


def gerar_clientes(quantidade=3000):
    linhas = []
    for numero in range(1, quantidade + 1):
        uf = random.choices(list(ESTADOS), weights=[e[1] for e in ESTADOS.values()])[0]
        sorteio = random.random()
        estado = ESTADOS[uf][0] if sorteio < 0.08 else uf.lower() if sorteio < 0.14 else uf
        faixa = random.choices(["18-24", "25-34", "35-44", "45-59", "60+", ""], [18, 33, 24, 15, 6, 4])[0]
        linhas.append([f"C{numero:05d}", estado, faixa])
    salvar("clientes.csv", ["cliente_id", "estado", "faixa_etaria"], linhas)
    return [linha[0] for linha in linhas]


def gerar_vendas(produtos, clientes):
    pedidos, itens, devolucoes = [], [], []
    dia, numero = INICIO, 0
    while dia <= FIM:
        media = 11 * SAZONALIDADE[dia.month - 1] * (1.18 if dia.year == 2025 else 1)
        for _ in range(max(1, round(random.gauss(media, 3)))):
            numero += 1
            pedido = f"PED{numero:06d}"
            canal = sortear(CANAIS)
            status = "Cancelado" if random.random() < 0.04 else "Entregue"
            pedidos.append([pedido, data_br(dia), random.choice(clientes), baguncar(canal), baguncar(status)])
            for produto in random.sample(produtos, random.choices([1, 2, 3], [60, 28, 12])[0]):
                quantidade = random.choices([1, 2, 3], [78, 17, 5])[0]
                itens.append([pedido, produto["id"], quantidade, br(produto["preco"]),
                              random.choice(DESCONTO_CANAL[canal])])
                chance = produto["devolucao"] * (1.35 if canal == "Marketplace" else 1)
                data_devolucao = dia + timedelta(days=random.randint(3, 25))
                if status == "Entregue" and random.random() < chance and data_devolucao <= FIM:
                    motivos = ["Tamanho errado", "Não gostou", "Defeito", "Atraso na entrega", ""]
                    pesos = [55, 22, 8, 10, 5] if produto["categoria"] == "Moda" else [0, 30, 42, 22, 6]
                    devolucoes.append([pedido, produto["id"], data_br(data_devolucao),
                                       random.randint(1, quantidade), random.choices(motivos, pesos)[0]])
        dia += timedelta(days=1)
    for lista, repetidos in ((pedidos, 90), (itens, 70), (devolucoes, 15)):
        for linha in random.sample(lista, repetidos):
            lista.insert(random.randrange(len(lista)), list(linha))
    salvar("pedidos.csv", ["pedido_id", "data_pedido", "cliente_id", "canal", "status"], pedidos)
    salvar("itens_pedido.csv", ["pedido_id", "produto_id", "quantidade", "preco_unitario", "desconto_pct"], itens)
    salvar("devolucoes.csv", ["pedido_id", "produto_id", "data_devolucao", "quantidade", "motivo"], devolucoes)


def gerar_assinaturas(clientes, quantidade=1500):
    linhas = []
    for numero, cliente in enumerate(random.sample(clientes, quantidade), 1):
        inicio = INICIO + timedelta(days=int(730 * random.random() ** 0.85))
        plano = random.choices(list(PLANOS), [p[1] for p in PLANOS.values()])[0]
        valor, _, risco = PLANOS[plano]
        cancelamento, motivo = "", ""
        for mes in range(1, 24):
            vencimento = somar_meses(inicio, mes)
            if vencimento > FIM:
                break
            if random.random() < risco * (2.1 if mes <= 3 else 0.8):
                cancelamento = data_br(vencimento)
                motivo = random.choices(["Preço", "Pouco uso", "Atendimento", "Foi para concorrente", ""],
                                        [38, 27, 14, 16, 5])[0]
                break
        linhas.append([f"A{numero:05d}", cliente, plano, br(valor), data_br(inicio), cancelamento, motivo])
    salvar("assinaturas.csv", ["assinatura_id", "cliente_id", "plano", "valor_mensal", "data_inicio",
                               "data_cancelamento", "motivo_cancelamento"], linhas)


produtos = gerar_produtos()
clientes = gerar_clientes()
gerar_vendas(produtos, clientes)
gerar_assinaturas(clientes)
