"""Páginas do código de desconto PadelPROShop em várias línguas (para a pesquisa do código em cada país).

  site/es/codigo-descuento-padelproshop/
  site/pt/codigo-desconto-padelproshop/
  site/de/padelproshop-gutscheincode/
  site/fr/code-promo-padelproshop/
  site/it/codice-sconto-padelproshop/
  + nl, sv, da, no, fi, pl, ar (NEW)

Chamado por paginas.py (build(cat) devolve os caminhos, para o sitemap). Os textos estão em LANGS.
"""
import datetime, html, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
URL = 'https://padelcoupon.com'
CODE = 'PADELPT'
EN_PATH = 'padelproshop-discount-code/'

MONTHS = {
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
    'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre',
    'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
}

LANGS = {
    'es': dict(path='es/codigo-descuento-padelproshop/', shop='',  # español = raíz de la tienda
        title='Código descuento PadelPROShop: PADELPT – 10% en todo ({month})',
        desc='Código descuento PadelPROShop válido: PADELPT te da un 10% de descuento en toda la tienda, también en productos rebajados. Cómo usarlo y las mejores ofertas de hoy.',
        h1='Código descuento PadelPROShop: PADELPT',
        lede='10% de descuento en todo, también en productos ya rebajados. Comprobado en {month}.',
        promo='{name} hasta el {day} de {month_end}: el código también se aplica sobre los precios de la {name}.',
        cta='Ir a PadelPROShop con el código', copy='Copiar código', copied='¡Copiado!', off='10% en todo',
        how='Cómo usar el código', steps=['Pulsa «Ir a PadelPROShop con el código»: el descuento se aplica solo en tu cesta.',
            'Si compras directamente en la tienda, copia PADELPT y pégalo en el campo «Código de descuento» al pagar.',
            'Comprueba que el 10% aparece en el resumen del pedido antes de pagar.'],
        deals='Las mejores ofertas de hoy con el código', withcode='con el código', buy='Ver en la tienda',
        compare='Compara más de 350 palas por precio, nivel, forma y peso →',
        faq='Preguntas frecuentes', qa=[
            ('¿Hay un código descuento para PadelPROShop?', 'Sí. PADELPT te da un 10% de descuento en todo en padelproshop.com.'),
            ('¿Funciona en productos rebajados?', 'Sí. Se aplica a todos los productos, incluidos los que ya están de oferta y promociones como la Cyber Week.'),
            ('¿Cómo aplico el código?', 'Usa cualquier botón de esta página y se aplica automáticamente, o escribe PADELPT en el campo de código al pagar.'),
            ('¿Esta es la web de PadelPROShop?', 'No. padelcoupon es un comparador independiente; las compras se hacen en padelproshop.com.')],
        foot='padelcoupon es un comparador independiente, no gestionado por PadelPROShop. Precios y stock de padelproshop.com, actualizados cada día.'),
    'pt': dict(path='pt/codigo-desconto-padelproshop/', shop='/pt',
        title='Código de desconto PadelPROShop: PADELPT – 10% em tudo ({month})',
        desc='Código de desconto PadelPROShop válido: PADELPT dá 10% de desconto em toda a loja, também em produtos em promoção. Como usar e as melhores ofertas de hoje.',
        h1='Código de desconto PadelPROShop: PADELPT',
        lede='10% de desconto em tudo, também em produtos já em promoção. Verificado em {month}.',
        promo='{name} até {day} de {month_end}: o código também se aplica sobre os preços da {name}.',
        cta='Ir para a PadelPROShop com o código', copy='Copiar código', copied='Copiado!', off='10% em tudo',
        how='Como usar o código', steps=['Carrega em «Ir para a PadelPROShop com o código»: o desconto fica aplicado no carrinho.',
            'Se comprares diretamente na loja, copia PADELPT e cola-o no campo «Código de desconto» ao finalizar a compra.',
            'Confirma que os 10% aparecem no resumo da encomenda antes de pagar.'],
        deals='As melhores ofertas de hoje com o código', withcode='com o código', buy='Ver na loja',
        compare='Compara mais de 350 raquetes por preço, nível, forma e peso →',
        faq='Perguntas frequentes', qa=[
            ('Há um código de desconto para a PadelPROShop?', 'Sim. PADELPT dá 10% de desconto em tudo em padelproshop.com.'),
            ('Funciona em produtos em promoção?', 'Sim. Aplica-se a todos os produtos, incluindo os que já estão em promoção e campanhas como a Cyber Week.'),
            ('Como aplico o código?', 'Usa qualquer botão desta página e fica aplicado automaticamente, ou escreve PADELPT no campo do código ao pagar.'),
            ('Este é o site da PadelPROShop?', 'Não. O padelcoupon é um comparador independente; as compras são feitas em padelproshop.com.')],
        foot='O padelcoupon é um comparador independente, não gerido pela PadelPROShop. Preços e stock de padelproshop.com, atualizados todos os dias.'),
    'de': dict(path='de/padelproshop-gutscheincode/', shop='/de',
        title='PadelPROShop Gutscheincode: PADELPT – 10 % auf alles ({month})',
        desc='Gültiger PadelPROShop Gutscheincode: Mit PADELPT bekommst du 10 % Rabatt auf das gesamte Sortiment, auch auf reduzierte Artikel. So löst du ihn ein, plus die besten Angebote von heute.',
        h1='PadelPROShop Gutscheincode: PADELPT',
        lede='10 % Rabatt auf alles – auch auf bereits reduzierte Artikel. Geprüft im {month}.',
        promo='{name} bis {day}. {month_end}: Der Code gilt auch zusätzlich zu den {name}-Preisen.',
        cta='Mit Code zu PadelPROShop', copy='Code kopieren', copied='Kopiert!', off='10 % auf alles',
        how='So löst du den Code ein', steps=['Klicke auf „Mit Code zu PadelPROShop“: Der Rabatt wird automatisch in deinem Warenkorb angewendet.',
            'Du kaufst direkt im Shop? Kopiere PADELPT und füge ihn an der Kasse im Feld „Rabattcode“ ein.',
            'Prüfe vor dem Bezahlen, ob die 10 % in der Bestellübersicht abgezogen werden.'],
        deals='Die besten Angebote von heute mit Code', withcode='mit Code', buy='Zum Shop',
        compare='Vergleiche über 350 Padelschläger nach Preis, Level, Form und Gewicht →',
        faq='Häufige Fragen', qa=[
            ('Gibt es einen Gutscheincode für PadelPROShop?', 'Ja. Mit PADELPT bekommst du 10 % Rabatt auf alles bei padelproshop.com.'),
            ('Gilt der Code auch für reduzierte Artikel?', 'Ja. Er gilt für alle Produkte, auch für bereits reduzierte Artikel und Aktionen wie die Cyber Week.'),
            ('Wie löse ich den Code ein?', 'Nutze einen beliebigen Button auf dieser Seite, dann wird er automatisch angewendet, oder gib PADELPT an der Kasse ein.'),
            ('Ist das die Website von PadelPROShop?', 'Nein. padelcoupon ist ein unabhängiges Vergleichsportal; gekauft wird bei padelproshop.com.')],
        foot='padelcoupon ist ein unabhängiges Vergleichsportal und wird nicht von PadelPROShop betrieben. Preise und Verfügbarkeit von padelproshop.com, täglich aktualisiert.'),
    'fr': dict(path='fr/code-promo-padelproshop/', shop='/fr',
        title='Code promo PadelPROShop : PADELPT – 10 % sur tout ({month})',
        desc='Code promo PadelPROShop valable : PADELPT te donne 10 % de réduction sur toute la boutique, même sur les articles déjà soldés. Comment l\'utiliser et les meilleures offres du jour.',
        h1='Code promo PadelPROShop : PADELPT',
        lede='10 % de réduction sur tout, même sur les articles déjà soldés. Vérifié en {month}.',
        promo='{name} jusqu\'au {day} {month_end} : le code s\'ajoute aussi aux prix de la {name}.',
        cta='Aller sur PadelPROShop avec le code', copy='Copier le code', copied='Copié !', off='10 % sur tout',
        how='Comment utiliser le code', steps=['Clique sur « Aller sur PadelPROShop avec le code » : la réduction s\'applique automatiquement à ton panier.',
            'Tu achètes directement sur la boutique ? Copie PADELPT et colle-le dans le champ « Code de réduction » au moment de payer.',
            'Vérifie que les 10 % apparaissent dans le récapitulatif de la commande avant de payer.'],
        deals='Les meilleures offres du jour avec le code', withcode='avec le code', buy='Voir en boutique',
        compare='Compare plus de 350 raquettes par prix, niveau, forme et poids →',
        faq='Questions fréquentes', qa=[
            ('Existe-t-il un code promo PadelPROShop ?', 'Oui. PADELPT te donne 10 % de réduction sur tout sur padelproshop.com.'),
            ('Le code fonctionne-t-il sur les articles soldés ?', 'Oui. Il s\'applique à tous les produits, y compris ceux déjà en promotion et pendant des opérations comme la Cyber Week.'),
            ('Comment appliquer le code ?', 'Utilise n\'importe quel bouton de cette page et il s\'applique automatiquement, ou saisis PADELPT dans le champ du code au paiement.'),
            ('Est-ce le site de PadelPROShop ?', 'Non. padelcoupon est un comparateur indépendant ; les achats se font sur padelproshop.com.')],
        foot='padelcoupon est un comparateur indépendant, non géré par PadelPROShop. Prix et stock de padelproshop.com, mis à jour chaque jour.'),
    'it': dict(path='it/codice-sconto-padelproshop/', shop='/it',
        title='Codice sconto PadelPROShop: PADELPT – 10% su tutto ({month})',
        desc='Codice sconto PadelPROShop valido: PADELPT ti dà il 10% di sconto su tutto il negozio, anche sui prodotti già scontati. Come usarlo e le migliori offerte di oggi.',
        h1='Codice sconto PadelPROShop: PADELPT',
        lede='10% di sconto su tutto, anche sui prodotti già scontati. Verificato a {month}.',
        promo='{name} fino al {day} {month_end}: il codice si aggiunge anche ai prezzi della {name}.',
        cta='Vai su PadelPROShop con il codice', copy='Copia il codice', copied='Copiato!', off='10% su tutto',
        how='Come usare il codice', steps=['Clicca su «Vai su PadelPROShop con il codice»: lo sconto viene applicato automaticamente al carrello.',
            'Acquisti direttamente nel negozio? Copia PADELPT e incollalo nel campo «Codice sconto» al momento del pagamento.',
            'Controlla che il 10% compaia nel riepilogo dell\'ordine prima di pagare.'],
        deals='Le migliori offerte di oggi con il codice', withcode='con il codice', buy='Vedi nel negozio',
        compare='Confronta oltre 350 racchette per prezzo, livello, forma e peso →',
        faq='Domande frequenti', qa=[
            ('Esiste un codice sconto per PadelPROShop?', 'Sì. PADELPT ti dà il 10% di sconto su tutto su padelproshop.com.'),
            ('Funziona sui prodotti già scontati?', 'Sì. Si applica a tutti i prodotti, compresi quelli già in offerta e promozioni come la Cyber Week.'),
            ('Come applico il codice?', 'Usa qualsiasi pulsante di questa pagina e viene applicato automaticamente, oppure inserisci PADELPT nel campo del codice al pagamento.'),
            ('È il sito di PadelPROShop?', 'No. padelcoupon è un comparatore indipendente; gli acquisti si fanno su padelproshop.com.')],
        foot='padelcoupon è un comparatore indipendente, non gestito da PadelPROShop. Prezzi e disponibilità da padelproshop.com, aggiornati ogni giorno.'),
}


NEW_MONTHS = {
 'nl':'januari februari maart april mei juni juli augustus september oktober november december',
 'sv':'januari februari mars april maj juni juli augusti september oktober november december',
 'da':'januar februar marts april maj juni juli august september oktober november december',
 'no':'januar februar mars april mai juni juli august september oktober november desember',
 'fi':'tammikuu helmikuu maaliskuu huhtikuu toukokuu kesäkuu heinäkuu elokuu syyskuu lokakuu marraskuu joulukuu',
 'pl':'styczeń luty marzec kwiecień maj czerwiec lipiec sierpień wrzesień październik listopad grudzień',
 'ar':'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر',
}
NEW = {
 'nl': dict(path='nl/padelproshop-kortingscode/', shop='/nl-nl',
  title='PadelPROShop kortingscode: PADELPT – 10% op alles ({month})',
  desc='Geldige PadelPROShop kortingscode: met PADELPT krijg je 10% korting op de hele winkel, ook op artikelen in de sale. Zo gebruik je hem, plus de beste deals van vandaag.',
  h1='PadelPROShop kortingscode: PADELPT',
  lede='10% korting op alles, ook op artikelen die al in de sale zijn. Bijgewerkt in {month}.',
  promo='{name} tot {day} {month_end}: de code komt ook bovenop de {name}-prijzen.',
  cta='Naar PadelPROShop met de code', copy='Code kopiëren', copied='Gekopieerd!', off='10% op alles',
  how='Zo gebruik je de code', steps=['Klik op „Naar PadelPROShop met de code”: de korting wordt automatisch in je winkelmandje toegepast.',
   'Koop je direct in de winkel? Kopieer PADELPT en plak hem bij het afrekenen in het veld „Kortingscode”.',
   'Controleer vóór het betalen of de 10% in het besteloverzicht staat.'],
  deals='De beste deals van vandaag met de code', withcode='met de code', buy='Bekijk in de shop',
  compare='Vergelijk meer dan 350 padelrackets op prijs, niveau, vorm en gewicht →',
  faq='Veelgestelde vragen', qa=[
   ('Is er een kortingscode voor PadelPROShop?', 'Ja. Met PADELPT krijg je 10% korting op alles bij padelproshop.com.'),
   ('Werkt de code ook op artikelen in de sale?', 'Ja. Hij geldt voor alle producten, ook voor artikelen die al afgeprijsd zijn en acties zoals Cyber Week.'),
   ('Hoe gebruik ik de code?', 'Gebruik een willekeurige knop op deze pagina en hij wordt automatisch toegepast, of typ PADELPT bij het afrekenen.'),
   ('Is dit de website van PadelPROShop?', 'Nee. padelcoupon is een onafhankelijke vergelijkingssite; je koopt op padelproshop.com.')],
  foot='padelcoupon is een onafhankelijke vergelijkingssite en wordt niet beheerd door PadelPROShop. Prijzen en voorraad van padelproshop.com, elke dag bijgewerkt.',
  upd='Pagina bijgewerkt op {date} · prijzen en deals worden elke dag vernieuwd'),
 'sv': dict(path='sv/padelproshop-rabattkod/', shop='/en-eu',
  title='PadelPROShop rabattkod: PADELPT – 10 % på allt ({month})',
  desc='Giltig rabattkod för PadelPROShop: PADELPT ger 10 % rabatt på hela butiken, även på reavaror. Så använder du den, plus dagens bästa erbjudanden.',
  h1='PadelPROShop rabattkod: PADELPT',
  lede='10 % rabatt på allt, även på varor som redan är på rea. Uppdaterad i {month}.',
  promo='{name} till {day} {month_end}: koden gäller även ovanpå {name}-priserna.',
  cta='Till PadelPROShop med koden', copy='Kopiera koden', copied='Kopierad!', off='10 % på allt',
  how='Så använder du koden', steps=['Klicka på ”Till PadelPROShop med koden”: rabatten läggs automatiskt till i din varukorg.',
   'Handlar du direkt i butiken? Kopiera PADELPT och klistra in den i fältet ”Rabattkod” i kassan.',
   'Kontrollera att de 10 % syns i ordersammanfattningen innan du betalar.'],
  deals='Dagens bästa erbjudanden med koden', withcode='med koden', buy='Se i butiken',
  compare='Jämför över 350 padelracketar efter pris, nivå, form och vikt →',
  faq='Vanliga frågor', qa=[
   ('Finns det en rabattkod för PadelPROShop?', 'Ja. PADELPT ger 10 % rabatt på allt på padelproshop.com.'),
   ('Gäller koden även på reavaror?', 'Ja. Den gäller alla produkter, även varor som redan är nedsatta och kampanjer som Cyber Week.'),
   ('Hur använder jag koden?', 'Använd valfri knapp på den här sidan så läggs den till automatiskt, eller skriv PADELPT i kassan.'),
   ('Är det här PadelPROShops webbplats?', 'Nej. padelcoupon är en oberoende jämförelsesajt; köpet görs på padelproshop.com.')],
  foot='padelcoupon är en oberoende jämförelsesajt och drivs inte av PadelPROShop. Priser och lagerstatus från padelproshop.com, uppdaterade varje dag.',
  upd='Sidan uppdaterad {date} · priser och erbjudanden uppdateras varje dag'),
 'da': dict(path='da/padelproshop-rabatkode/', shop='/da-dk',
  title='PadelPROShop rabatkode: PADELPT – 10 % på alt ({month})',
  desc='Gyldig rabatkode til PadelPROShop: PADELPT giver 10 % rabat på hele butikken, også på udsalgsvarer. Sådan bruger du den, plus dagens bedste tilbud.',
  h1='PadelPROShop rabatkode: PADELPT',
  lede='10 % rabat på alt, også på varer, der allerede er på udsalg. Opdateret i {month}.',
  promo='{name} til {day}. {month_end}: koden gælder også oven i {name}-priserne.',
  cta='Til PadelPROShop med koden', copy='Kopiér koden', copied='Kopieret!', off='10 % på alt',
  how='Sådan bruger du koden', steps=['Klik på “Til PadelPROShop med koden”: rabatten bliver automatisk lagt i din kurv.',
   'Køber du direkte i butikken? Kopiér PADELPT og indsæt den i feltet “Rabatkode” ved kassen.',
   'Tjek, at de 10 % står i ordreoversigten, før du betaler.'],
  deals='Dagens bedste tilbud med koden', withcode='med koden', buy='Se i butikken',
  compare='Sammenlign over 350 padelketsjere på pris, niveau, form og vægt →',
  faq='Ofte stillede spørgsmål', qa=[
   ('Findes der en rabatkode til PadelPROShop?', 'Ja. PADELPT giver 10 % rabat på alt på padelproshop.com.'),
   ('Virker koden også på udsalgsvarer?', 'Ja. Den gælder alle produkter, også varer, der allerede er nedsat, og kampagner som Cyber Week.'),
   ('Hvordan bruger jeg koden?', 'Brug en hvilken som helst knap på denne side, så bliver den lagt på automatisk, eller skriv PADELPT ved kassen.'),
   ('Er dette PadelPROShops hjemmeside?', 'Nej. padelcoupon er en uafhængig sammenligningsside; købet sker på padelproshop.com.')],
  foot='padelcoupon er en uafhængig sammenligningsside og drives ikke af PadelPROShop. Priser og lager fra padelproshop.com, opdateret hver dag.',
  upd='Siden opdateret {date} · priser og tilbud opdateres hver dag'),
 'no': dict(path='no/padelproshop-rabattkode/', shop='/en-int',
  title='PadelPROShop rabattkode: PADELPT – 10 % på alt ({month})',
  desc='Gyldig rabattkode for PadelPROShop: PADELPT gir 10 % rabatt på hele butikken, også på salgsvarer. Slik bruker du den, pluss dagens beste tilbud.',
  h1='PadelPROShop rabattkode: PADELPT',
  lede='10 % rabatt på alt, også på varer som allerede er på salg. Oppdatert i {month}.',
  promo='{name} til {day}. {month_end}: koden gjelder også på toppen av {name}-prisene.',
  cta='Til PadelPROShop med koden', copy='Kopier koden', copied='Kopiert!', off='10 % på alt',
  how='Slik bruker du koden', steps=['Klikk på «Til PadelPROShop med koden»: rabatten legges automatisk til i handlekurven.',
   'Handler du direkte i butikken? Kopier PADELPT og lim den inn i feltet «Rabattkode» i kassen.',
   'Sjekk at de 10 % vises i ordreoversikten før du betaler.'],
  deals='Dagens beste tilbud med koden', withcode='med koden', buy='Se i butikken',
  compare='Sammenlign over 350 padelracketer etter pris, nivå, form og vekt →',
  faq='Ofte stilte spørsmål', qa=[
   ('Finnes det en rabattkode for PadelPROShop?', 'Ja. PADELPT gir 10 % rabatt på alt på padelproshop.com.'),
   ('Gjelder koden også på salgsvarer?', 'Ja. Den gjelder alle produkter, også varer som allerede er nedsatt, og kampanjer som Cyber Week.'),
   ('Hvordan bruker jeg koden?', 'Bruk hvilken som helst knapp på denne siden, så legges den til automatisk, eller skriv PADELPT i kassen.'),
   ('Er dette nettsiden til PadelPROShop?', 'Nei. padelcoupon er en uavhengig sammenligningsside; kjøpet skjer på padelproshop.com.')],
  foot='padelcoupon er en uavhengig sammenligningsside og drives ikke av PadelPROShop. Priser og lager fra padelproshop.com, oppdatert hver dag.',
  upd='Siden oppdatert {date} · priser og tilbud oppdateres hver dag'),
 'fi': dict(path='fi/padelproshop-alennuskoodi/', shop='/en-eu',
  title='PadelPROShop alennuskoodi: PADELPT – 10 % kaikesta ({month})',
  desc='Voimassa oleva PadelPROShop-alennuskoodi: PADELPT antaa 10 % alennuksen koko kaupasta, myös alennustuotteista. Näin käytät sitä, sekä päivän parhaat tarjoukset.',
  h1='PadelPROShop alennuskoodi: PADELPT',
  lede='10 % alennus kaikesta, myös jo alennetuista tuotteista. Päivitetty: {month}.',
  promo='{name} {day}.{month_num}. asti: koodi toimii myös {name}-hintojen päälle.',
  cta='PadelPROShopiin koodin kanssa', copy='Kopioi koodi', copied='Kopioitu!', off='10 % kaikesta',
  how='Näin käytät koodia', steps=['Klikkaa ”PadelPROShopiin koodin kanssa”: alennus lisätään ostoskoriin automaattisesti.',
   'Ostatko suoraan kaupasta? Kopioi PADELPT ja liitä se kassalla kenttään ”Alennuskoodi”.',
   'Tarkista ennen maksamista, että 10 % näkyy tilauksen yhteenvedossa.'],
  deals='Päivän parhaat tarjoukset koodilla', withcode='koodilla', buy='Katso kaupassa',
  compare='Vertaa yli 350 padelmailaa hinnan, tason, muodon ja painon mukaan →',
  faq='Usein kysytyt kysymykset', qa=[
   ('Onko PadelPROShopiin alennuskoodia?', 'On. PADELPT antaa 10 % alennuksen kaikesta osoitteessa padelproshop.com.'),
   ('Toimiiko koodi alennustuotteisiin?', 'Toimii. Se koskee kaikkia tuotteita, myös jo alennettuja ja kampanjoita kuten Cyber Weekiä.'),
   ('Miten käytän koodia?', 'Käytä mitä tahansa tämän sivun painiketta, niin koodi lisätään automaattisesti, tai kirjoita PADELPT kassalla.'),
   ('Onko tämä PadelPROShopin sivusto?', 'Ei. padelcoupon on riippumaton vertailusivusto; ostokset tehdään osoitteessa padelproshop.com.')],
  foot='padelcoupon on riippumaton vertailusivusto, eikä sitä ylläpidä PadelPROShop. Hinnat ja saatavuus padelproshop.comista, päivitetään joka päivä.',
  upd='Sivu päivitetty {date} · hinnat ja tarjoukset päivittyvät joka päivä'),
 'pl': dict(path='pl/kod-rabatowy-padelproshop/', shop='/pl',
  title='Kod rabatowy PadelPROShop: PADELPT – 10% na wszystko ({month})',
  desc='Aktualny kod rabatowy PadelPROShop: PADELPT daje 10% zniżki na cały sklep, także na produkty w promocji. Jak go użyć i najlepsze oferty dnia.',
  h1='Kod rabatowy PadelPROShop: PADELPT',
  lede='10% zniżki na wszystko, także na produkty już przecenione. Aktualizacja: {month}.',
  promo='{name} do {day} {month_end_gen}: kod działa również na ceny z {name}.',
  cta='Przejdź do PadelPROShop z kodem', copy='Kopiuj kod', copied='Skopiowano!', off='10% na wszystko',
  how='Jak użyć kodu', steps=['Kliknij „Przejdź do PadelPROShop z kodem”: zniżka zostanie automatycznie dodana do koszyka.',
   'Kupujesz bezpośrednio w sklepie? Skopiuj PADELPT i wklej go w polu „Kod rabatowy” przy kasie.',
   'Przed zapłatą sprawdź, czy 10% widać w podsumowaniu zamówienia.'],
  deals='Najlepsze oferty dnia z kodem', withcode='z kodem', buy='Zobacz w sklepie',
  compare='Porównaj ponad 350 rakiet do padla według ceny, poziomu, kształtu i wagi →',
  faq='Najczęstsze pytania', qa=[
   ('Czy jest kod rabatowy do PadelPROShop?', 'Tak. PADELPT daje 10% zniżki na wszystko w padelproshop.com.'),
   ('Czy kod działa na produkty w promocji?', 'Tak. Obejmuje wszystkie produkty, także już przecenione i akcje takie jak Cyber Week.'),
   ('Jak użyć kodu?', 'Użyj dowolnego przycisku na tej stronie, a kod zostanie dodany automatycznie, albo wpisz PADELPT przy kasie.'),
   ('Czy to strona PadelPROShop?', 'Nie. padelcoupon to niezależna porównywarka; zakupy robisz na padelproshop.com.')],
  foot='padelcoupon to niezależna porównywarka, niezarządzana przez PadelPROShop. Ceny i dostępność z padelproshop.com, aktualizowane codziennie.',
  upd='Strona zaktualizowana {date} · ceny i oferty odświeżane codziennie'),
 'ar': dict(path='ar/padelproshop-discount-code/', shop='/en-sa',
  title='كود خصم PadelPROShop: ‏PADELPT – خصم 10% على كل شيء ({month})',
  desc='كود خصم PadelPROShop فعّال: يمنحك PADELPT خصمًا بنسبة 10% على المتجر بالكامل، حتى على المنتجات المخفّضة. طريقة الاستخدام وأفضل عروض اليوم.',
  h1='كود خصم PadelPROShop: ‏PADELPT',
  lede='خصم 10% على كل شيء، حتى على المنتجات المخفّضة مسبقًا. آخر تحديث: {month}.',
  promo='{name} حتى {day} {month_end}: يُضاف الكود أيضًا إلى أسعار {name}.',
  cta='اذهب إلى PadelPROShop مع الكود', copy='انسخ الكود', copied='تم النسخ!', off='خصم 10% على كل شيء',
  how='طريقة استخدام الكود', steps=['اضغط على «اذهب إلى PadelPROShop مع الكود»: يُطبَّق الخصم تلقائيًا في سلة التسوق.',
   'إذا كنت تشتري من المتجر مباشرة، انسخ PADELPT والصقه في خانة «كود الخصم» عند الدفع.',
   'تأكّد من ظهور خصم 10% في ملخص الطلب قبل الدفع.'],
  deals='أفضل عروض اليوم مع الكود', withcode='مع الكود', buy='عرض في المتجر',
  compare='قارن أكثر من 350 مضرب بادل حسب السعر والمستوى والشكل والوزن ←',
  faq='الأسئلة الشائعة', qa=[
   ('هل يوجد كود خصم لمتجر PadelPROShop؟', 'نعم. يمنحك PADELPT خصمًا بنسبة 10% على كل المنتجات في padelproshop.com.'),
   ('هل يعمل الكود على المنتجات المخفّضة؟', 'نعم. يسري على جميع المنتجات، بما فيها المخفّضة مسبقًا والعروض مثل Cyber Week.'),
   ('كيف أستخدم الكود؟', 'استخدم أي زر في هذه الصفحة وسيُطبَّق تلقائيًا، أو اكتب PADELPT في خانة الكود عند الدفع.'),
   ('هل هذا موقع PadelPROShop؟', 'لا. padelcoupon موقع مقارنة مستقل؛ وتتم عمليات الشراء على padelproshop.com.')],
  foot='padelcoupon موقع مقارنة مستقل ولا تديره PadelPROShop. الأسعار والتوفر من padelproshop.com، وتُحدَّث يوميًا. المتجر متوفر باللغة الإنجليزية.',
  upd='آخر تحديث للصفحة: {date} · تُحدَّث الأسعار والعروض يوميًا'),
}
UPD_OLD = {'es':'Página actualizada el {date} · precios y ofertas actualizados cada día',
 'pt':'Página atualizada a {date} · preços e ofertas atualizados todos os dias',
 'de':'Seite aktualisiert am {date} · Preise und Angebote werden täglich aktualisiert',
 'fr':'Page mise à jour le {date} · prix et offres actualisés chaque jour',
 'it':'Pagina aggiornata il {date} · prezzi e offerte aggiornati ogni giorno'}

MONTHS.update(NEW_MONTHS)
LANGS.update(NEW)
for _l, _t in UPD_OLD.items():
    LANGS[_l]['upd'] = _t
PL_GEN = 'stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia'.split()


def fmt_date(lang, d):
    m = MONTHS[lang].split()
    if lang == 'pl':
        return f'{d.day} {PL_GEN[d.month - 1]} {d.year}'
    if lang == 'fi':
        return f'{d.day}.{d.month}.{d.year}'
    if lang in ('de', 'da', 'no'):
        return f'{d.day}. {m[d.month - 1]} {d.year}'
    if lang == 'pt' or lang == 'es':
        return f'{d.day} de {m[d.month - 1]} de {d.year}'
    return f'{d.day} {m[d.month - 1]} {d.year}'


def eur(x, lang):
    s = f'{x:,.2f}'
    if lang in ('es', 'pt', 'de', 'it', 'nl'):
        s = s.replace(',', 'X').replace('.', ',').replace('X', '.')
    elif lang in ('fr', 'sv', 'da', 'no', 'fi', 'pl'):
        s = s.replace(',', '\u00a0').replace('.', ',')
    return f'{s} €'


def hreflangs():
    links = [f'<link rel="alternate" hreflang="en" href="{URL}/{EN_PATH}">', f'<link rel="alternate" hreflang="x-default" href="{URL}/{EN_PATH}">']
    links += [f'<link rel="alternate" hreflang="{l}" href="{URL}/{d["path"]}">' for l, d in LANGS.items()]
    return '\n'.join(links)


def deals(cat, n=6):
    items = [x for x in cat['rackets'] + cat.get('products', []) if x['available'] and x['rrp'] > x['price']]
    items.sort(key=lambda x: (x.get('rank') if x.get('rank') is not None else 10**6, -(1 - x['price'] / x['rrp'])))
    good = [x for x in items if 1 - x['price'] / x['rrp'] >= 0.2]
    return (good or items)[:n]


CSS = '''*{box-sizing:border-box;min-width:0}body{margin:0;background:#f4f6f9;color:#12202f;font:16px/1.6 Sora,system-ui,sans-serif}
a{color:inherit}.strip{background:#d4f24a;color:#0f1b2d;text-align:center;font-size:14px;padding:9px 16px}.strip b{font-weight:800}
.top{background:#0f1b2d}.tin{max-width:1000px;margin:auto;padding:14px 20px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.logo{font:800 22px/1 Sora,system-ui,sans-serif;letter-spacing:-.035em;color:#fff;text-decoration:none}.logo span{color:#d4f24a}
.langs{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}.langs a{color:#c9d3e2;text-decoration:none;font-size:13px;font-weight:600;padding:4px 8px;border-radius:6px}.langs a[aria-current]{background:#d4f24a;color:#0f1b2d}
main{max-width:1000px;margin:auto;padding:32px 20px 48px}
h1{font-size:clamp(28px,4.4vw,44px);line-height:1.1;letter-spacing:-.03em;margin:0}h2{font-size:22px;margin:36px 0 12px;letter-spacing:-.01em}
.lede{color:#5b6b7c;font-size:17px;margin:12px 0 0}.promo{display:inline-block;background:#c8322b;color:#fff;border-radius:8px;padding:6px 10px;font-size:14px;font-weight:600;margin-top:12px}
.coupon{margin-top:24px;display:flex;flex-wrap:wrap;align-items:stretch;background:#0f1b2d;color:#fff;border-radius:18px;overflow:hidden}
.coupon .c1{flex:1 1 260px;padding:22px 24px}.coupon small{color:#c9d3e2;font-size:13px}.coupon strong{display:block;font-size:40px;letter-spacing:.06em;color:#d4f24a;line-height:1.1;margin:4px 0}
.coupon .c2{flex:1 1 260px;display:flex;flex-direction:column;gap:10px;justify-content:center;padding:22px 24px;border-left:2px dashed #ffffff40}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 18px;border-radius:12px;font:700 15px Sora,system-ui,sans-serif;text-decoration:none;cursor:pointer;border:0}
.b1{background:#d4f24a;color:#0f1b2d}.b2{background:transparent;color:#fff;border:1.5px solid #ffffff66}
ol.steps{padding-left:22px;margin:0}ol.steps li{margin:6px 0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.card{background:#fff;border:1px solid #dde3ea;border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.card .im{aspect-ratio:5/4;display:grid;place-items:center;background:#fff;border-bottom:1px solid #eef1f5}.card img{width:80%;height:80%;object-fit:contain}
.card .bd{padding:12px 14px 14px;display:flex;flex-direction:column;gap:4px;flex:1}.card .br{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#5b6b7c}
.card h3{font-size:15px;font-weight:600;line-height:1.3;margin:0}.card .pr{margin:6px 0 10px}.card s{color:#5b6b7c;font-size:13px}.card b{font-size:20px;margin-left:4px}.card em{display:block;font-style:normal;font-size:12px;color:#2e7d5b;font-weight:600}
.card .btn{margin-top:auto;min-height:44px}
.cmp{display:inline-block;margin-top:18px;font-weight:700}
details{border-bottom:1px solid #dde3ea;padding:12px 0}summary{cursor:pointer;font-weight:600}details p{color:#5b6b7c;margin:8px 0 0}
[dir=rtl] .coupon .c2{border-left:0;border-right:2px dashed #ffffff40}[dir=rtl] ol.steps{padding-left:0;padding-right:22px}[dir=rtl] .langs{margin-left:0;margin-right:auto}
.upd{font-size:13px;color:#2e7d5b;font-weight:600;margin:10px 0 0}.upd::before{content:'● ';color:#2ea36b}
footer{max-width:1000px;margin:auto;padding:0 20px 40px;color:#5b6b7c;font-size:13px}
@media(max-width:700px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.langs{margin:0 auto}.tin{justify-content:center}.coupon strong{font-size:34px}.coupon .c2{border-left:0;border-top:2px dashed #ffffff40}[dir=rtl] .coupon .c2{border-right:0}}
'''


def page(lang, d, cat, promo):
    today = datetime.date.today()
    months = MONTHS[lang].split()
    month = f'{months[today.month - 1]} {today.year}'
    promo_html = ''
    if promo:
        end = datetime.date.fromisoformat(promo['end'])
        promo_html = '<div class="promo">' + html.escape(d['promo'].format(name=promo['name'], day=end.day, month_end=months[end.month - 1], month_num=end.month, month_end_gen=PL_GEN[end.month - 1])) + '</div>'
    shop_link = f'https://padelproshop.com/discount/{CODE}?redirect={d["shop"] or "/"}'
    cards = []
    for x in deals(cat):
        img = x.get('imgLocal') or x.get('img') or ''
        was = f'<s>{eur(x["rrp"], lang)}</s>' if x['rrp'] > x['priceCode'] else ''
        buy = x['buy']
        cards.append(f'<article class="card"><div class="im"><img src="{html.escape(img)}" alt="{html.escape(x["name"])}" loading="lazy"></div><div class="bd">'
                     f'<span class="br">{html.escape(x["brand"])}</span><h3>{html.escape(x["name"])}</h3>'
                     f'<div class="pr">{was}<b>{eur(x["priceCode"], lang)}</b><em>{d["withcode"]} {CODE}</em></div>'
                     f'<a class="btn b1" href="{html.escape(buy)}" target="_blank" rel="noopener">{d["buy"]}</a></div></article>')
    langs = ''.join(f'<a href="/{dd["path"]}" hreflang="{l}"{" aria-current=page" if l == lang else ""}>{l.upper()}</a>' for l, dd in LANGS.items())
    langs = f'<a href="/{EN_PATH}" hreflang="en">EN</a>' + langs
    faq_html = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in d['qa'])
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in d['qa']]}, ensure_ascii=False)
    title = d['title'].format(month=month)
    return f'''<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang == 'ar' else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(d['desc'])}">
<link rel="canonical" href="{URL}/{d['path']}">
{hreflangs()}
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(d['desc'])}"><meta property="og:url" content="{URL}/{d['path']}"><meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Ccircle cx=%2216%22 cy=%2216%22 r=%2214%22 fill=%22%23d4f24a%22/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="strip" href="{shop_link}" target="_blank" rel="noopener sponsored"><b>{CODE} · {d['off']}</b> · PadelPROShop →</a>
<header class="top"><div class="tin"><a class="logo" href="/">padel<span>coupon</span></a><nav class="langs" aria-label="Language">{langs}</nav></div></header>
<main>
  <h1>{html.escape(d['h1'])}</h1>
  <p class="lede">{html.escape(d['lede'].format(month=month))}</p>
  {promo_html}
  <p class="upd">{html.escape(d['upd'].format(date=fmt_date(lang, today)))}</p>
  <div class="coupon"><div class="c1"><small>PadelPROShop</small><strong>{CODE}</strong><small>{d['off']}</small></div>
  <div class="c2"><a class="btn b1" href="{html.escape(shop_link)}" target="_blank" rel="noopener">{d['cta']}</a><button class="btn b2" type="button" id="cp">{d['copy']}</button></div></div>
  <h2>{d['how']}</h2>
  <ol class="steps">{''.join(f'<li>{html.escape(s)}</li>' for s in d['steps'])}</ol>
  <h2>{d['deals']}</h2>
  <div class="grid">{''.join(cards)}</div>
  <a class="cmp" href="/" dir="auto">{d['compare']}</a>
  <h2>{d['faq']}</h2>
  {faq_html}
</main>
<footer>{html.escape(d['foot'])}</footer>
<script>document.getElementById('cp').addEventListener('click',async e=>{{try{{await navigator.clipboard.writeText('{CODE}');e.target.textContent={json.dumps(d['copied'])}}}catch(x){{e.target.textContent='{CODE}'}}}});</script>
</body>
</html>
'''


def build(cat):
    promo = cat['meta'].get('promo')
    if promo and datetime.date.today().isoformat() > promo['end']:
        promo = None
    paths = []
    for lang, d in LANGS.items():
        out = P('site', d['path'])
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(lang, d, cat, promo))
        paths.append(d['path'])
    return paths
