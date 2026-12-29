# padelcoupon.com

Comparador de raquetes, sapatilhas e sacos de padel da PadelPROShop, com o código de desconto PADEL10.

## Como funciona

Todos os dias às 05:17 (UTC) o GitHub corre `.github/workflows/daily.yml`, que:

1. `scripts/fetch.py` descarrega o catálogo da loja (preços, stock, textos e tabelas em inglês);
2. `scripts/normalizar.py` normaliza as especificações das raquetes;
3. `scripts/outros.py` junta as sapatilhas e os sacos;
4. `scripts/imagens.py` descarrega as fotos novas para `site/img/`;
5. `scripts/paginas.py` gera as páginas, o `sitemap.xml` e o `robots.txt`;
6. publica a pasta `site/` no GitHub Pages (padelcoupon.com).

## Coisas que podes mudar à mão

- **Produto do dia:** em `dados/destaques.json`, acrescenta `"AAAA-MM-DD": id_da_raquete`. Sem entrada, o site escolhe sozinho.
- **Promoção ativa:** em `dados/promocao.json`, muda o nome, as datas (`start`, `end`) e as coleções da loja. Fora das datas, a faixa e o filtro desaparecem sozinhos.
- **Textos de cada página (título, descrição para o Google, título grande):** em `scripts/paginas.py`.
- **Design e funcionamento da página:** em `templates/index.html`.

Depois de guardares uma alteração nestes ficheiros, o site é refeito automaticamente.

## Reels do Instagram

`reels/` gera três reels por dia (8h quiz da raquete do dia, 14h e 20h corridas, hora de Lisboa) e o workflow `reels.yml` publica-os.

- `IG_TOKEN` (segredo): chave do Instagram. Sem ela, o reel só segue para o Telegram do João.
- `REELS_PAUSA=1` (variável): pára tudo.
- Testar no computador: `python reels/build.py race --test`
