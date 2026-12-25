"""Store texts. Edit here, then run build_metadata.py."""
PRIV = 'https://mortukans.github.io/beetbox/privacy.html'
END = {'en': '\nTerms: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/\nPrivacy: '+PRIV}
M = {}
EN = dict(name='Beetbox: Veggie Band Music', subtitle='Plant seeds, grow a groove', promo='Drop a seed into the soil and a singing vegetable pops out on the beat. Everything fits together, so every garden you plant is a real song.',
 keywords='beat,maker,loop,mixer,rhythm,mix,song,creator,jam,funk,lofi,synth,toy,drum,family,vegetable,garden',
 desc='''Plant a seed. One bar later a vegetable pops out of the soil and sings. Plant another one. It fits, because everything here always fits.

Beetbox is a music toy for everyone. You do not need to read notes, keep time or know what a synth is.

MEET THE BAND
• Beet drums and leads the way
• Three Peas shake in one pod
• Carrot plays bass on a garden trowel
• Onion sings, and cries on the high notes
• Corn lights up its kernels, note by note
• Aubergine hums warm chords, half asleep
• Chili has the lead and a short temper
• Mushroom makes the odd sounds

PLAY WITH IT
• Tap a vegetable for its next tune, three each
• Hold it to hear it alone
• Swipe down to hide it in the soil, swipe up to harvest it
• Water the band for a build-up and a drop
• Shake the phone for a surprise mix that always grooves

THREE GARDENS
• Morning Bed: sunny funk, 112 BPM
• Night Soil: slow beats by moonlight, 84 BPM
• Greenhouse: dreamy synths under glass, 100 BPM
Each garden has 24 loops of its own, and the band dresses for it.

FIND THE NINE SECRETS
Some vegetables have history together. Put the right ones in the bed and they start a show. Every find fills a page in your garden diary.

KEEP IT AND SHARE IT
Save your mixes and record films of 30, 45 or 60 seconds. Songs can leave as a sound file.

CALM ABOUT MONEY
The free version has all of Morning Bed, five vegetables of Night Soil and three saved mixes. It shows ads, but never while music plays: a banner in the mix list and in the diary, and now and then a full page after you leave a garden. One ad opens the Greenhouse for a day, if you want that.

BEETBOX PRO
All gardens, all vegetables, unlimited mixes, every mix as a song file, films without our mark, no ads. Monthly, yearly with a 7-day free trial, or one payment for life. Subscriptions renew until cancelled. You can cancel any time in your Apple account.

FOR ALL AGES
No chat, no accounts, no profiles. We ask once for a year of birth and keep only the age group. Ads are child-safe for everyone, there is never a tracking question, and under 16 a grown-up check comes before purchases and links.

All characters and all sounds were made for Beetbox.
''', new='The first harvest: three gardens, eight vegetables, 72 loops and nine secrets.')
EN['desc'] += END['en']; M['en-US'] = EN
M['en-GB'] = dict(EN)
M['de-DE'] = dict(name='Beetbox: Gemüseband & Musik', subtitle='Säen, gießen, Groove ernten', promo='Leg einen Samen in die Erde und im Takt springt ein singendes Gemüse heraus. Alles passt zusammen, darum wird jedes Beet ein echter Song.',
 keywords='beat,maker,loop,mixer,rhythmus,song,mix,lofi,synth,funk,drums,familie,spielzeug,garten,klang,jam',
 desc='''Leg einen Samen in die Erde. Einen Takt später springt ein Gemüse heraus und singt. Pflanz noch eins. Es passt, denn hier passt immer alles.

Beetbox ist ein Musikspielzeug für alle. Du musst keine Noten lesen, keinen Takt halten und nicht wissen, was ein Synthesizer ist.

DIE BAND
• Rote Bete trommelt und gibt den Ton an
• Drei Erbsen rasseln in einer Schote
• Karotte spielt Bass auf einer Gartenkelle
• Zwiebel singt und weint bei den hohen Tönen
• Mais lässt seine Körner leuchten, Ton für Ton
• Aubergine summt warme Akkorde, halb im Schlaf
• Chili spielt die Melodie und ist schnell auf hundert
• Pilz macht die seltsamen Geräusche

SO SPIELST DU
• Tipp ein Gemüse an und es singt seine nächste Melodie, drei hat jedes
• Halte es gedrückt, um es allein zu hören
• Wisch nach unten und es versteckt sich, nach oben und du erntest es
• Gieß die Band: Spannung, Stille, los
• Schüttle das iPhone für einen Überraschungsmix, der immer groovt

DREI GÄRTEN
• Morgenbeet: sonniger Funk, 112 BPM
• Nachterde: langsame Beats im Mondlicht, 84 BPM
• Gewächshaus: verträumte Synths unter Glas, 100 BPM
Jeder Garten hat 24 eigene Loops, und die Band zieht sich passend an.

NEUN GEHEIMNISSE
Manche Gemüse haben eine gemeinsame Vergangenheit. Setz die richtigen ins Beet und sie starten eine Show. Jeder Fund füllt eine Seite in deinem Gartentagebuch.

BEHALTEN UND TEILEN
Speichere deine Mixe und nimm Filme von 30, 45 oder 60 Sekunden auf. Songs kannst du als Tondatei teilen.

ENTSPANNT BEIM GELD
Gratis sind das ganze Morgenbeet, fünf Gemüse der Nachterde und drei gespeicherte Mixe. Es gibt Werbung, aber nie, während Musik läuft: ein Banner in der Mixliste und im Tagebuch und ab und zu eine ganze Seite, nachdem du einen Garten verlassen hast. Wenn du magst, öffnet eine Werbung das Gewächshaus für einen Tag.

BEETBOX PRO
Alle Gärten, alle Gemüse, unbegrenzt viele Mixe, jeder Mix als Songdatei, Filme ohne unser Zeichen, keine Werbung. Monatlich, jährlich mit 7 Tagen gratis oder einmal bezahlen. Abos verlängern sich bis zur Kündigung. Kündigen kannst du jederzeit in deinem Apple Account.

FÜR JEDES ALTER
Kein Chat, keine Konten, keine Profile. Wir fragen einmal nach dem Geburtsjahr und merken uns nur die Altersgruppe. Werbung ist für alle kindgerecht eingestellt, eine Tracking-Frage gibt es nie, und unter 16 kommt vor Käufen und Links eine Aufgabe für Erwachsene.

Alle Figuren und alle Klänge wurden für Beetbox gemacht.

Nutzungsbedingungen: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Datenschutz: '''+PRIV, new='Die erste Ernte: drei Gärten, acht Gemüse, 72 Loops und neun Geheimnisse.')
M['fr-FR'] = dict(name='Beetbox : musique potagère', subtitle='Semez, arrosez, ça groove', promo='Posez une graine en terre et un légume chanteur surgit en rythme. Tout s’accorde toujours, alors chaque potager devient une vraie chanson.',
 keywords='beat,maker,boucle,mixeur,rythme,chanson,son,mix,lofi,synthe,funk,drum,famille,jouet,jardin,legume',
 desc='''Plantez une graine. Une mesure plus tard, un légume sort de terre et chante. Plantez-en un autre. Il s’accorde, car ici tout s’accorde toujours.

Beetbox est un jouet musical pour tout le monde. Pas besoin de lire les notes, de tenir le rythme ni de savoir ce qu’est un synthé.

LE GROUPE
• Betterave tient la batterie et mène la danse
• Trois Petits pois secouent dans une seule cosse
• Carotte joue de la basse sur un transplantoir
• Oignon chante et pleure dans les aigus
• Maïs allume ses grains, note après note
• Aubergine fredonne des accords doux, à moitié endormie
• Piment tient la mélodie et s’emporte vite
• Champignon s’occupe des sons bizarres

POUR JOUER
• Touchez un légume pour son air suivant, il en a trois
• Restez appuyé pour l’entendre seul
• Vers le bas, il se cache dans la terre. Vers le haut, vous le récoltez
• Arrosez le groupe : la tension monte, puis tout repart
• Secouez l’iPhone pour un mix surprise qui groove toujours

TROIS JARDINS
• Un potager du matin, funk et ensoleillé, 112 BPM
• Un jardin de nuit, lent, au clair de lune, 84 BPM
• Une serre aux synthés rêveurs, 100 BPM
Chaque jardin a 24 boucles à lui, et le groupe change de tenue.

NEUF SECRETS
Certains légumes ont un passé commun. Réunissez les bons et le spectacle commence. Chaque découverte remplit une page de votre carnet de jardin.

GARDEZ ET PARTAGEZ
Enregistrez vos mix et filmez 30, 45 ou 60 secondes. Les chansons peuvent aussi sortir en fichier audio.

TRANQUILLE CÔTÉ ARGENT
Gratuit : tout le potager du matin, cinq légumes de la nuit et trois mix enregistrés. Il y a des pubs, mais jamais pendant la musique : une bannière dans la liste des mix et dans le carnet, et parfois une pleine page après avoir quitté un jardin. Si vous le voulez, une pub ouvre la serre pour une journée.

BEETBOX PRO
Tous les jardins, tous les légumes, mix illimités, chaque mix en fichier audio, films sans notre marque, aucune pub. Au mois, à l’année avec 7 jours gratuits, ou en un seul paiement. Les abonnements se renouvellent jusqu’à résiliation, possible à tout moment dans votre compte Apple.

POUR TOUS LES ÂGES
Pas de chat, pas de compte, pas de profil. Nous demandons une fois l’année de naissance et ne gardons que la tranche d’âge. Publicités adaptées aux enfants pour tous, jamais de demande de suivi, et avant 16 ans une question pour adultes avant les achats et les liens.

Tous les personnages et tous les sons ont été créés pour Beetbox.

Conditions : https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Confidentialité : '''+PRIV, new='La première récolte : trois jardins, huit légumes, 72 boucles et neuf secrets.')
M['es-ES'] = dict(name='Beetbox: música de la huerta', subtitle='Siembra, riega y cosecha ritmo', promo='Pon una semilla en la tierra y una verdura cantante sale al compás. Todo encaja siempre, así que cada huerto acaba siendo una canción.',
 keywords='beat,maker,loop,mezclador,crear,cancion,sonido,mix,lofi,sinte,funk,bajo,familia,juguete,verdura,jam',
 desc='''Planta una semilla. Un compás después sale una verdura de la tierra y canta. Planta otra. Encaja, porque aquí siempre encaja todo.

Beetbox es un juguete musical para cualquiera. No hace falta leer notas, llevar el ritmo ni saber qué es un sintetizador.

LA BANDA
• Remolacha toca la batería y manda
• Tres Guisantes agitan dentro de una vaina
• Zanahoria toca el bajo con una pala de jardín
• Cebolla canta y llora en los agudos
• Maíz enciende sus granos, nota a nota
• Berenjena tararea acordes cálidos medio dormida
• Chile lleva la melodía y se enfada rápido
• Seta hace los sonidos raros

CÓMO SE JUEGA
• Toca una verdura y canta su siguiente melodía, tiene tres
• Mantenla pulsada para oírla sola
• Hacia abajo se esconde en la tierra, hacia arriba la cosechas
• Riega a la banda: sube la tensión y estalla
• Agita el iPhone para una mezcla sorpresa que siempre funciona

TRES JARDINES
• Uno de mañana con funk soleado, 112 BPM
• Uno de noche, lento, a la luz de la luna, 84 BPM
• Un invernadero de sintetizadores soñadores, 100 BPM
Cada jardín tiene 24 loops propios y la banda se viste para la ocasión.

NUEVE SECRETOS
Algunas verduras tienen un pasado común. Junta a las correctas y empieza el espectáculo. Cada hallazgo llena una página de tu diario del jardín.

GUARDA Y COMPARTE
Guarda tus mezclas y graba vídeos de 30, 45 o 60 segundos. Las canciones también salen como archivo de audio.

SIN AGOBIOS
Gratis: todo el jardín de la mañana, cinco verduras del de noche y tres mezclas guardadas. Hay anuncios, pero nunca mientras suena la música: un banner en la lista de mezclas y en el diario y, de vez en cuando, una página completa al salir de un jardín. Si quieres, un anuncio abre el invernadero durante un día.

BEETBOX PRO
Todos los jardines, todas las verduras, mezclas sin límite, cada mezcla como archivo de audio, vídeos sin nuestra marca y sin anuncios. Al mes, al año con 7 días gratis o con un solo pago. Las suscripciones se renuevan hasta que las canceles, cuando quieras, en tu cuenta de Apple.

PARA TODAS LAS EDADES
Sin chat, sin cuentas, sin perfiles. Preguntamos una vez el año de nacimiento y guardamos solo el grupo de edad. Anuncios aptos para menores para todos, nunca una pregunta de rastreo y, con menos de 16 años, una pregunta para adultos antes de compras y enlaces.

Todos los personajes y todos los sonidos se han hecho para Beetbox.

Condiciones: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Privacidad: '''+PRIV, new='La primera cosecha: tres jardines, ocho verduras, 72 loops y nueve secretos.')
M['pl'] = dict(name='Beetbox: warzywny zespół', subtitle='Zasiej ziarno, zbierz muzykę', promo='Włóż nasiono do ziemi, a śpiewające warzywo wyskoczy w rytm. Wszystko zawsze do siebie pasuje, więc każda grządka staje się piosenką.',
 keywords='beat,maker,loop,mikser,rytm,piosenka,dźwięk,mix,lofi,synth,funk,perkusja,rodzina,zabawka,ogród,jam',
 desc='''Zasiej nasiono. Takt później warzywo wyskakuje z ziemi i śpiewa. Zasiej następne. Pasuje, bo tutaj zawsze wszystko pasuje.

Beetbox to muzyczna zabawka dla każdego. Nie musisz czytać nut, trzymać rytmu ani wiedzieć, czym jest syntezator.

ZESPÓŁ
• Burak gra na bębnach i prowadzi
• Trzy Groszki grzechoczą w jednym strąku
• Marchewka gra na basie z ogrodowej łopatki
• Cebula śpiewa, a przy wysokich dźwiękach płacze
• Kukurydza zapala ziarna, nuta po nucie
• Bakłażan mruczy ciepłe akordy, na wpół śpiąc
• Chili prowadzi melodię i szybko się denerwuje
• Grzyb wydaje dziwne dźwięki

JAK SIĘ GRA
• Stuknij warzywo, a zaśpiewa kolejną z trzech melodii
• Przytrzymaj, żeby usłyszeć je solo
• W dół chowa się w ziemi, w górę je zbierasz
• Podlej zespół: rośnie napięcie, a potem wybuch
• Potrząśnij iPhone’em po miks-niespodziankę, który zawsze brzmi

TRZY OGRODY
• Poranna grządka: słoneczny funk, 112 BPM
• Nocna gleba: wolne bity przy księżycu, 84 BPM
• Szklarnia: rozmarzone syntezatory, 100 BPM
Każdy ogród ma 24 własne pętle, a zespół przebiera się na każdą okazję.

DZIEWIĘĆ SEKRETÓW
Niektóre warzywa mają wspólną przeszłość. Posadź właściwe, a zacznie się pokaz. Każde odkrycie wypełnia stronę dziennika ogrodu.

ZACHOWAJ I UDOSTĘPNIJ
Zapisuj miksy i nagrywaj filmy po 30, 45 lub 60 sekund. Piosenkę można też wysłać jako plik dźwiękowy.

SPOKOJNIE O PIENIĄDZACH
Za darmo: cała Poranna grządka, pięć warzyw Nocnej gleby i trzy zapisane miksy. Są reklamy, ale nigdy podczas muzyki: baner na liście miksów i w dzienniku oraz czasem cała strona po wyjściu z ogrodu. Jeśli chcesz, jedna reklama otwiera Szklarnię na dobę.

BEETBOX PRO
Wszystkie ogrody i warzywa, miksy bez limitu, każdy miks jako plik, filmy bez naszego znaku, zero reklam. Miesięcznie, rocznie z 7 dniami za darmo albo raz na zawsze. Subskrypcje odnawiają się do anulowania. Anulujesz w każdej chwili na koncie Apple.

DLA KAŻDEGO WIEKU
Bez czatu, kont i profili. Raz pytamy o rok urodzenia i zapisujemy tylko grupę wiekową. Reklamy dla wszystkich w ustawieniach dla dzieci, nigdy pytania o śledzenie, a poniżej 16 lat zadanie dla dorosłych przed zakupami i linkami.

Wszystkie postacie i dźwięki powstały dla Beetbox.

Warunki: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Prywatność: '''+PRIV, new='Pierwsze zbiory: trzy ogrody, osiem warzyw, 72 pętle i dziewięć sekretów.')
M['pt-BR'] = dict(name='Beetbox: banda da horta', subtitle='Plante, regue e colha música', promo='Coloque uma semente na terra e um legume cantor salta no ritmo. Tudo sempre combina, então cada horta que você planta vira uma canção.',
 keywords='beat,maker,loop,mixer,ritmo,criar,som,mix,lofi,sintetizador,funk,bateria,família,brinquedo,jardim',
 desc='''Plante uma semente. Um compasso depois um legume salta da terra e canta. Plante outra. Combina, porque aqui tudo sempre combina.

Beetbox é um brinquedo musical para todo mundo. Você não precisa ler notas, manter o ritmo nem saber o que é um sintetizador.

A BANDA
• Beterraba toca bateria e lidera
• Três Ervilhas chacoalham em uma vagem
• Cenoura toca baixo em uma pá de jardim
• Cebola canta e chora nas notas agudas
• Milho acende os grãos, nota por nota
• Berinjela cantarola acordes quentes, meio dormindo
• Pimenta faz o solo e perde a paciência rápido
• Cogumelo faz os sons estranhos

COMO BRINCAR
• Toque em um legume para ouvir a próxima melodia, são três
• Segure para ouvir só ele
• Para baixo ele se esconde na terra, para cima você colhe
• Regue a banda: a tensão sobe e tudo volta com força
• Agite o iPhone para um mix surpresa que sempre funciona

TRÊS JARDINS
• Um canteiro da manhã com funk ensolarado, 112 BPM
• Uma horta da noite, lenta, ao luar, 84 BPM
• Uma estufa de sintetizadores sonhadores, 100 BPM
Cada jardim tem 24 loops próprios, e a banda troca de roupa.

NOVE SEGREDOS
Alguns legumes têm história juntos. Plante os certos e o show começa. Cada descoberta preenche uma página do seu diário.

GUARDE E COMPARTILHE
Salve seus mixes e grave filmes de 30, 45 ou 60 segundos. As músicas também saem como arquivo de som.

TRANQUILO COM DINHEIRO
Grátis: todo o canteiro da manhã, cinco legumes da noite e três mixes salvos. Há anúncios, mas nunca enquanto a música toca: um banner na lista de mixes e no diário e, às vezes, uma página inteira depois que você sai de um jardim. Se quiser, um anúncio abre a estufa por um dia.

BEETBOX PRO
Todos os jardins e legumes, mixes sem limite, cada mix como arquivo de som, filmes sem a nossa marca, sem anúncios. Por mês, por ano com 7 dias grátis ou em um pagamento único. As assinaturas se renovam até serem canceladas. Cancele quando quiser na sua conta Apple.

PARA TODAS AS IDADES
Sem chat, sem contas, sem perfis. Perguntamos uma vez o ano de nascimento e guardamos só a faixa de idade. Anúncios adequados para crianças para todos, nunca uma pergunta de rastreamento e, antes dos 16, uma conta para adultos antes de compras e links.

Todos os personagens e todos os sons foram feitos para o Beetbox.

Termos: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Privacidade: '''+PRIV, new='A primeira colheita: três jardins, oito legumes, 72 loops e nove segredos.')
M['lv'] = dict(name='Beetbox: dārzeņu grupa', subtitle='Iesēj sēklu, izaudzē mūziku', promo='Ieliec sēklu zemē, un taktī izlec dziedošs dārzenis. Viss vienmēr sader kopā, tāpēc katra dobe kļūst par īstu dziesmu.',
 keywords='bīts,cilpa,mikseris,ritms,dziesma,skaņa,mikss,lofi,sintezators,fanks,bungas,ģimenei,rotaļa,dārzs',
 desc='''Iesēj sēklu. Pēc takts no zemes izlec dārzenis un dzied. Iesēj vēl vienu. Tas sader, jo te vienmēr viss sader.

Beetbox ir mūzikas rotaļlieta visiem. Nav jāprot notis, nav jātur ritms un nav jāzina, kas ir sintezators.

GRUPA
• Biete sit bungas un ir vadītāja
• Trīs Zirņi grabina vienā pākstī
• Burkāns spēlē basu uz dārza lāpstiņas
• Sīpols dzied un augstajās notīs raud
• Kukurūza iededz graudus, noti pēc nots
• Baklažāns pa miegam dungo siltus akordus
• Čili ved melodiju un ātri aizsvilstas
• Sēne taisa dīvainās skaņas

KĀ SPĒLĒT
• Pieskaries dārzenim, un tas dzied nākamo no trim melodijām
• Turi, lai dzirdētu to vienu pašu
• Uz leju tas paslēpjas zemē, uz augšu tu to novāc
• Aplej grupu: spriedze aug, un tad viss aiziet
• Pakrati iPhone un saņem pārsteiguma miksu, kas vienmēr skan

TRĪS DĀRZI
• Rīta dobe: saulains fanks, 112 BPM
• Nakts zeme: lēni ritmi mēnesgaismā, 84 BPM
• Siltumnīca: sapņaini sintezatori zem stikla, 100 BPM
Katram dārzam ir 24 savas cilpas, un grupa tam saģērbjas.

DEVIŅI NOSLĒPUMI
Dažiem dārzeņiem ir kopīga pagātne. Iestādi īstos kopā, un sākas šovs. Katrs atradums aizpilda lapu dārza dienasgrāmatā.

SAGLABĀ UN DALIES
Saglabā miksus un ieraksti 30, 45 vai 60 sekunžu filmas. Dziesmu var nosūtīt arī kā skaņas failu.

MIERĪGI PAR NAUDU
Bez maksas ir visa Rīta dobe, pieci Nakts zemes dārzeņi un trīs saglabāti miksi. Ir reklāmas, bet nekad, kamēr skan mūzika: josla miksu sarakstā un dienasgrāmatā un šad tad pilna lapa pēc iziešanas no dārza. Ja gribi, viena reklāma atver Siltumnīcu uz dienu.

BEETBOX PRO
Visi dārzi, visi dārzeņi, neierobežoti miksi, katrs mikss kā skaņas fails, filmas bez mūsu zīmes, bez reklāmām. Mēnesī, gadā ar 7 dienām bez maksas vai viens maksājums uz visiem laikiem. Abonementi atjaunojas, līdz tos atceļ. Atcelt var jebkurā laikā savā Apple kontā.

VISIEM VECUMIEM
Bez čata, kontiem un profiliem. Vienreiz pajautājam dzimšanas gadu un paturam tikai vecuma grupu. Reklāmas visiem ir bērniem piemērotas, izsekošanas jautājuma nav nekad, un līdz 16 gadiem pirms pirkumiem un saitēm ir uzdevums pieaugušajiem.

Visi varoņi un visas skaņas ir radītas Beetbox.

Noteikumi: https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Privātums: '''+PRIV, new='Pirmā raža: trīs dārzi, astoņi dārzeņi, 72 cilpas un deviņi noslēpumi.')
