from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3, os, random, hashlib
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'konkou-septa-xK9mP3!')
CORS(app)
DB_PATH = os.path.join(os.path.dirname(__file__), 'scores.db')

# ── BANK KESYON (SOU SÈVÈ — PA JWENN NAN HTML) ───────────────────────────────
QUESTIONS = {
  "geo": {
    "easy": [
      {"q":"Ki kapital peyi Fransè?","opts":["Pari","Lyon","Masey","Bòdo"],"ans":0},
      {"q":"Ki pi gwo osean sou tè a?","opts":["Atlantik","Endyen","Pasifik","Arktik"],"ans":2},
      {"q":"Ki kontinen ki pi gran nan mond lan?","opts":["Afrik","Azì","Ewòp","Amerik"],"ans":1},
      {"q":"Ki rivyè ki pi long nan mond lan?","opts":["Amazon","Nil","Mississippi","Yangtsé"],"ans":1},
      {"q":"Ki peyi ki gen pi gwo popilasyon?","opts":["Amerik","Zend","Lachin","Ris"],"ans":2},
    ],
    "medium": [
      {"q":"Ki kapital peyi Ostri?","opts":["Viyen","Bèlin","Zirik","Praj"],"ans":0},
      {"q":"Ki peyi ki sou kontinan Oseani ki pi gran?","opts":["Nouyelan","Ostralazi","Papwazi","Fidji"],"ans":1},
      {"q":"Ki mòn ki pi wo nan mond lan?","opts":["K2","Everès","Kilimanjaro","Elbrous"],"ans":1},
      {"q":"Ki dlo ki pi fon nan mond lan?","opts":["Titikas","Baikal","Kaspyen","Superyè"],"ans":1},
      {"q":"Ki peyi ki gen pi gwo sifas nan Afrik?","opts":["Niyeryèl","Aljeri","Kongo","Soudi"],"ans":1},
    ],
    "hard": [
      {"q":"Ki kapital peyi Kazikastan?","opts":["Almaati","Astana","Bishkek","Tashkent"],"ans":1},
      {"q":"Ki peyi ki genyen pi piti sifas nan Azì?","opts":["Singapou","Maldiv","Bahrèn","Brounèy"],"ans":1},
      {"q":"Ki mòn ki nan fwontiyè Frannce ak Itali?","opts":["Alps","Pirine","Apèn","Jura"],"ans":0},
      {"q":"Ki kapital peyi Bhutan?","opts":["Thimphou","Kathmandou","Dhaka","Colombo"],"ans":0},
      {"q":"Ki dlo ki nan fwontiyè Etazini ak Kanada ki pi gwo?","opts":["Superyè","Michigan","Huron","Eriye"],"ans":0},
    ],
  },
  "sci": {
    "easy": [
      {"q":"Ki planèt ki pi pre solèy la?","opts":["Venis","Tè","Mas","Mèki"],"ans":3},
      {"q":"Ki elemant chimik ki gen senbòl 'O'?","opts":["Ò","Oksijèn","Osmiyòm","Òganik"],"ans":1},
      {"q":"Ki vitès limyè a nan vid?","opts":["100 000 km/s","300 000 km/s","150 000 km/s","500 000 km/s"],"ans":1},
      {"q":"Konbyen zo ki nan kò yon moun granmoun?","opts":["196","206","216","226"],"ans":1},
      {"q":"Ki gaz ki konpoze prensipalman atmosfè Tè a?","opts":["Oksijèn","Kabonik","Azòt","Ijidwojèn"],"ans":2},
    ],
    "medium": [
      {"q":"Ki atom ki pi piti nan tablo peryodik la?","opts":["Elyòm","Ijidwojèn","Litiòm","Beryòm"],"ans":1},
      {"q":"Ki ògan ki filtre san nan kò moun?","opts":["Poumon","Rèn","Fwa","Kè"],"ans":1},
      {"q":"Ki siyifikasyon sigle ADN?","opts":["Asid Deoksyribonukleyik","Asid Nitrik","Azòt Diazòt Nasyonal","Asid Dinukleik"],"ans":0},
      {"q":"Ki planèt ki gen pi gwo volim nan sistèm solèy la?","opts":["Satin","Jipitè","Inirèn","Neptin"],"ans":1},
      {"q":"Ki teori ki esplike evolisyon espès yo?","opts":["Newton","Darwin","Einstein","Pasteur"],"ans":1},
    ],
    "hard": [
      {"q":"Ki pati selil la ki kontwole ereditè?","opts":["Mitokondri","Rilozòm","Nwayo","Manbràn"],"ans":2},
      {"q":"Ki kòs prensip inèsi a?","opts":["Newton","Einstein","Galilé","Kepler"],"ans":0},
      {"q":"Ki valè konstan Plank la?","opts":["6.63×10⁻³⁴ J·s","9.11×10⁻³¹ kg","1.38×10⁻²³ J/K","3×10⁸ m/s"],"ans":0},
      {"q":"Ki pwosesis ki pwodui énerji nan solèy la?","opts":["Fizyon nikleyè","Fizyon chimik","Fizyon niklèer","Kombiston"],"ans":0},
      {"q":"Ki pati nan sèvo ki kontwole ekilibr?","opts":["Serebra","Bèlwèl","Sèvèlèt","Pon"],"ans":2},
    ],
  },
  "hist": {
    "easy": [
      {"q":"Ki ane Ayiti te deklare endepandans li?","opts":["1789","1804","1810","1820"],"ans":1},
      {"q":"Ki ane Gè Mondyal Dezyèm nan te fini?","opts":["1943","1944","1945","1946"],"ans":2},
      {"q":"Ki sivilizasyon ki te konstwi piramid Ejipt yo?","opts":["Romen","Grèk","Ejiptyèn","Babilonyen"],"ans":2},
      {"q":"Ki prezidan premye Etazini?","opts":["Lincoln","Jefferson","Washington","Adams"],"ans":2},
      {"q":"Ki moun ki te envante laprès prentan?","opts":["Gutenberg","Edison","Bell","Franklin"],"ans":0},
    ],
    "medium": [
      {"q":"Ki ane Revolisyon Fransèz la te kòmanse?","opts":["1776","1789","1793","1799"],"ans":1},
      {"q":"Ki peyi Napoléon Bonaparte te fèt?","opts":["Frannce","Itali","Kòs","Lèspay"],"ans":2},
      {"q":"Ki batay ki te fini rejim Desalin?","opts":["Batay Vetiyè","Batay Ravinn Bonnèt","Batay Laplèn","Batay Krèt-a-Pie"],"ans":1},
      {"q":"Ki ane mi Bèlin nan te tonbe?","opts":["1987","1988","1989","1990"],"ans":2},
      {"q":"Ki ane Amerik te deklare endepandans li?","opts":["1770","1775","1776","1783"],"ans":2},
    ],
    "hard": [
      {"q":"Ki trete ki te fini Gè Mondyal Youn nan?","opts":["Trete Versay","Trete Pari","Trete Vyen","Trete Lond"],"ans":0},
      {"q":"Ki ane anpayè Otoman an te tonbe?","opts":["1918","1921","1922","1923"],"ans":3},
      {"q":"Ki lidè ki te fonde Repiblik Popilè Lachin nan 1949?","opts":["Sun Yat-sen","Deng Xiaoping","Mao Zedong","Jiang Zemin"],"ans":2},
      {"q":"Ki ane Konstitisyon Ayiti 1987 la te adopte?","opts":["1985","1986","1987","1988"],"ans":2},
      {"q":"Ki moun ki te ekri 'The Prince'?","opts":["Voltaire","Machiavel","Rousseau","Montesquieu"],"ans":1},
    ],
  },
  "sport": {
    "easy": [
      {"q":"Konbyen jwè ki genyen nan yon ekip foutbòl sou teren?","opts":["9","10","11","12"],"ans":2},
      {"q":"Ki peyi ki òganize Koup Divin FIFA 2022 la?","opts":["Risi","Emira Arab","Katar","Arabikasayidi"],"ans":2},
      {"q":"Nan ki espò yo itilize yon raket e yon balòn jòn?","opts":["Badminton","Squash","Tenis","Ping-pong"],"ans":2},
      {"q":"Ki distans yon kous maraton?","opts":["21 km","42.195 km","40 km","50 km"],"ans":1},
      {"q":"Ki ekip foutbòl ki rele 'Les Bleus'?","opts":["Bèljik","Pòtigal","Frannce","Lèspay"],"ans":2},
    ],
    "medium": [
      {"q":"Ki espò Usain Bolt pratike?","opts":["Naje","Espri","Sote","Jète"],"ans":1},
      {"q":"Nan ki peyi yo pratike Sumo?","opts":["Lachin","Korè","Japon","Vyetnam"],"ans":2},
      {"q":"Konbyen mèt piscine nòmal pou naje konpetisyon?","opts":["25m","50m","75m","100m"],"ans":1},
      {"q":"Ki trofè yo ba pi bon jwè Mondyal FIFA chak ane?","opts":["Bawon dò","Balon dò","Trofè dò","Bòt dò"],"ans":1},
      {"q":"Ki peyi ki gen pi plis tit Koup Divin?","opts":["Aljemàn","Itali","Brezil","Frannce"],"ans":2},
    ],
    "hard": [
      {"q":"Ki rekor mond Usain Bolt nan 100m?","opts":["9.58s","9.69s","9.72s","9.81s"],"ans":0},
      {"q":"Ki moun ki genyen pi plis tit Wimbledon masculin?","opts":["Federer","Djokovic","Nadal","Sampras"],"ans":1},
      {"q":"Ki ane Olimpik modèn nan premye te fèt?","opts":["1892","1896","1900","1904"],"ans":1},
      {"q":"Konbyen sèt pou genyen yon match grand chèlèm masculin?","opts":["2","3","4","5"],"ans":1},
      {"q":"Ki espò 'Jai-alai' soti?","opts":["Lèspay","Meksik","Pèyi Bask","Kiba"],"ans":2},
    ],
  },
  "tech": {
    "easy": [
      {"q":"Ki konpayi ki devlope iPhone a?","opts":["Samsung","Apple","Google","Microsoft"],"ans":1},
      {"q":"Ki lang pwogramason ki kreye HTML?","opts":["Java","Python","Tim Berners-Lee","C++"],"ans":2},
      {"q":"Ki siyifikasyon 'CPU'?","opts":["Central Processing Unit","Computer Power Unit","Core Program Utility","Central Program User"],"ans":0},
      {"q":"Ki rezo sosyal Mark Zuckerberg fonde?","opts":["Twitter","Instagram","Facebook","TikTok"],"ans":2},
      {"q":"Ki motè rechèch ki pi popilè nan mond lan?","opts":["Bing","Yahoo","Google","DuckDuckGo"],"ans":2},
    ],
    "medium": [
      {"q":"Ki siyifikasyon 'AI'?","opts":["Automated Internet","Artificial Intelligence","Advanced Integration","Applied Innovation"],"ans":1},
      {"q":"Ki lang pwogramason Python kreye pa ki moun?","opts":["Linus Torvalds","Guido van Rossum","James Gosling","Dennis Ritchie"],"ans":1},
      {"q":"Ki pwotokòl yo itilize pou voye imèl?","opts":["FTP","HTTP","SMTP","SSH"],"ans":2},
      {"q":"Ki konpayi ki fabrike chip M1 ak M2 yo?","opts":["Intel","AMD","Qualcomm","Apple"],"ans":3},
      {"q":"Ki sistèm operasyon ki baze sou Linux ki pi popilè?","opts":["Ubuntu","Windows","macOS","Android"],"ans":0},
    ],
    "hard": [
      {"q":"Ki siyifikasyon 'DNS'?","opts":["Digital Network System","Domain Name System","Data Node Service","Dynamic Net Stack"],"ans":1},
      {"q":"Ki algoritm yo itilize nan Bitcoin pou minen?","opts":["RSA","SHA-256","AES","MD5"],"ans":1},
      {"q":"Ki lang pou kreye Android app yo ofisyèlman?","opts":["Swift","Kotlin/Java","C#","Python"],"ans":1},
      {"q":"Ki valè ki stoke nan yon bit?","opts":["0 a 255","0 oubyen 1","-128 a 127","0 a 1023"],"ans":1},
      {"q":"Ki pwotokòl sekirize kominikasyon sou entènèt?","opts":["HTTP","FTP","TLS/SSL","UDP"],"ans":2},
    ],
  },
  "art": {
    "easy": [
      {"q":"Ki moun ki pent tablo Mona Lisa a?","opts":["Michelange","Raphael","Leonardo da Vinci","Picasso"],"ans":2},
      {"q":"Ki moun ki ekri 'Don Quichotte'?","opts":["Shakespeare","Cervantes","Hugo","Tolstoy"],"ans":1},
      {"q":"Ki moun ki konpoze Symphony No. 5?","opts":["Mozart","Bach","Beethoven","Vivaldi"],"ans":2},
      {"q":"Ki moun ki ekri teyat 'Roméo et Juliette'?","opts":["Molière","Shakespeare","Racine","Corneille"],"ans":1},
      {"q":"Ki koulè ou jwenn lè ou melanje wouj ak ble?","opts":["Vèt","Oranj","Violèt","Maron"],"ans":2},
    ],
    "medium": [
      {"q":"Ki moun ki pent 'La Nuit étoilée'?","opts":["Gauguin","Monet","Van Gogh","Renoir"],"ans":2},
      {"q":"Ki estil atis Pablo Picasso te kre?","opts":["Impresyonism","Siperyalism","Kibism","Dadaism"],"ans":2},
      {"q":"Ki lang Molière te ekri nan?","opts":["Fransè","Panyòl","Itayen","Anglè"],"ans":0},
      {"q":"Ki moun ki ekri 'Les Misérables'?","opts":["Balzac","Victor Hugo","Flaubert","Zola"],"ans":1},
      {"q":"Ki enstwoumman mizik ki gen 88 twouch?","opts":["Orgue","Akòdeon","Pyano","Klavsen"],"ans":2},
    ],
    "hard": [
      {"q":"Ki ane Eiffel Tower yo te konstwi?","opts":["1885","1887","1889","1891"],"ans":2},
      {"q":"Ki moun ki ekri 'À la recherche du temps perdu'?","opts":["Proust","Kafka","Joyce","Borges"],"ans":0},
      {"q":"Ki moun ki pent seyling Chapèl Sikstin?","opts":["Raphael","Bernini","Michelange","Leonardo"],"ans":2},
      {"q":"Ki moun ki konpoze 'The Four Seasons'?","opts":["Handel","Vivaldi","Bach","Corelli"],"ans":1},
      {"q":"Ki estil achitekti ki klase Notre-Dame de Paris?","opts":["Baròk","Romanèsk","Gotik","Renèsans"],"ans":2},
    ],
  },
  "math": {
    "easy": [
      {"q":"Ki valè pi (π) aproksimativman?","opts":["2.14","3.14","4.14","3.41"],"ans":1},
      {"q":"Konbyen kote ki nan yon triyang?","opts":["2","3","4","5"],"ans":1},
      {"q":"Ki rezilta 12 × 12?","opts":["124","144","132","148"],"ans":1},
      {"q":"Ki nòm ki gen ka 'rannk' (√)?","opts":["Pwisan","Rasin kare","Logaritm","Faktoryèl"],"ans":1},
      {"q":"Konbyen fè 1000 milis?","opts":["1 segond","1 minit","1 è","1 jou"],"ans":0},
    ],
    "medium": [
      {"q":"Ki se lwa Pitagò a?","opts":["a+b=c","a²+b²=c²","a×b=c²","a²-b²=c"],"ans":1},
      {"q":"Ki rezilta 7! (sèt faktoryèl)?","opts":["720","1440","5040","2520"],"ans":2},
      {"q":"Ki angle ki nan yon kare?","opts":["45°","60°","90°","120°"],"ans":2},
      {"q":"Ki formil perimèt sèk la?","opts":["πr²","2πr","πd²","4πr"],"ans":1},
      {"q":"Ki valè log₁₀(100)?","opts":["1","2","10","100"],"ans":1},
    ],
    "hard": [
      {"q":"Ki sa yo rele yon matris ki transpose li menm?","opts":["Matris diagonale","Matris simètrik","Matris invers","Matris idantite"],"ans":1},
      {"q":"Ki nòm pou diferansyasyon y = xⁿ?","opts":["n·xⁿ","n·xⁿ⁻¹","xⁿ⁺¹/(n+1)","n/x"],"ans":1},
      {"q":"Ki nòm pou yon nòm ki divisib pa tout faktè li yo?","opts":["Nòm pafè","Nòm premye","Nòm konpozit","Nòm Fibonacci"],"ans":0},
      {"q":"Ki rezilta e^(iπ) + 1 = ?","opts":["1","2i","0","-1"],"ans":2},
      {"q":"Ki formil volim yon sfè?","opts":["4πr²","(4/3)πr³","πr²h","2πr³"],"ans":1},
    ],
  },
  "food": {
    "easy": [
      {"q":"Ki pye bwa ki bay kawfè a?","opts":["Kakawo","Kafèye","Tèfen","Venila"],"ans":1},
      {"q":"Ki peyi pizza soti?","opts":["Frannce","Grès","Itali","Espay"],"ans":2},
      {"q":"Ki legim ki wouj e yo itilize nan salad?","opts":["Kawòt","Tomat","Bètrav","Piman"],"ans":1},
      {"q":"Ki fwi ki gen pi plis Vitamin C?","opts":["Ponm","Grenadya","Sitron","Bannann"],"ans":2},
      {"q":"Sushi soti nan ki peyi?","opts":["Lachin","Korè","Vyetnam","Japon"],"ans":3},
    ],
    "medium": [
      {"q":"Ki pwodui yo fè Tofou avèk li?","opts":["Pwa","Soja","Lanti","Mayi"],"ans":1},
      {"q":"Ki fromaj ki gen tou nan li ki soti Frannce?","opts":["Parmezan","Ementhal","Gouda","Kamambèr"],"ans":3},
      {"q":"Ki gra ki nan beurre (bè)?","opts":["Gra végétal","Gra animal","Lwil mineral","Gra sit"],"ans":1},
      {"q":"Ki epis ki plis chè nan mond lan?","opts":["Safran","Vanilin","Kanèl","Kadamòm"],"ans":0},
      {"q":"Ki manje Ayisyen ki fèt avèk mayi moulen?","opts":["Diri kole","Mais moulin","Akasan","Tonmtonm"],"ans":1},
    ],
    "hard": [
      {"q":"Ki pye bwa ki bay vanilin natirèl la?","opts":["Ògkide vanilin","Kafèye","Kanèlye","Annatoye"],"ans":0},
      {"q":"Ki reyaksyon chimik ki fè pen monte?","opts":["Fermentasyon","Oksijènasyon","Idroliz","Emilsifikasyon"],"ans":0},
      {"q":"Ki teknik kwit manje ki itilize vapè dlo?","opts":["Griye","Etive","Frite","Bouyi"],"ans":1},
      {"q":"Ki sous pwotein ki soti nan bèt lanmè?","opts":["Kazeyin","Albumine","Kolajèn","Tmiyosin"],"ans":3},
      {"q":"Ki manje Japon ki fèt avèk lwit frete?","opts":["Sashimi","Tempura","Oyster Ponzu","Kakiage"],"ans":1},
    ],
  },
  "animals": {
    "easy": [
      {"q":"Ki pi gwo animal sou tè a kounye a?","opts":["Elefan","Ipopatam","Jiraf","Rino"],"ans":0},
      {"q":"Ki animal ki gen kòl ki pi long?","opts":["Elefan","Jiraf","Chamèl","Zebr"],"ans":1},
      {"q":"Konbyen pye aranyen genyen?","opts":["6","7","8","9"],"ans":2},
      {"q":"Ki zwazo ki kouri pi vit?","opts":["Egle","Otrich","Pengouen","Flamingo"],"ans":1},
      {"q":"Ki animal ki bay lèt pou fè fromaj?","opts":["Bourik","Kabrit","Pou","Poul"],"ans":1},
    ],
    "medium": [
      {"q":"Ki mamifè ki ka vole?","opts":["Flingo","Syo","Chavsouri","Ekiyon"],"ans":2},
      {"q":"Ki animal ki gen pi gwo sèvo an propòsyon ak kò l?","opts":["Elefan","Delfin","Chimpanze","Moun"],"ans":3},
      {"q":"Konbyen tan yon elefan ansent?","opts":["6 mwa","12 mwa","18 mwa","22 mwa"],"ans":3},
      {"q":"Ki rèptil ki pi long nan mond lan?","opts":["Kayman","Kòdye Retikilè","Mamba","Monitor"],"ans":1},
      {"q":"Ki animal ki gen san ble?","opts":["Oktopu","Kalmò","Kwab","Tout sa yo"],"ans":3},
    ],
    "hard": [
      {"q":"Ki espès zwazo ki gen pi piti ak pi gwo espèsman?","opts":["Mesang","Wazo-mouch","Pàt","Wanga-nègès"],"ans":1},
      {"q":"Ki pyes ki itilize sèvo tout moso li?","opts":["Chyen","Moun","Delfin","Tout mamifè"],"ans":3},
      {"q":"Ki animal ki pwodui echolocation?","opts":["Delfin","Chavsouri","Balèn","Tout sa yo"],"ans":3},
      {"q":"Ki nòm syantifik krab fè-chwal?","opts":["Limulus polyphemus","Xiphosura","Chelicerata","Mérostomes"],"ans":0},
      {"q":"Ki animal ki gen sèvo distribye nan tout kò l?","opts":["Estafis","Oktopu","Poulp","Kalmò"],"ans":1},
    ],
  },
  "haiti": {
    "easy": [
      {"q":"Ki ane batay Bwa Kayiman an te fèt?","opts":["1789","1791","1793","1795"],"ans":1},
      {"q":"Ki kapital Ayiti?","opts":["Kap-Ayisyen","Pòtoprens","Jakmel","Okay"],"ans":1},
      {"q":"Ki lang ofisyèl Ayiti yo?","opts":["Kreyòl sèlman","Fransè sèlman","Kreyòl ak Fransè","Anglè ak Fransè"],"ans":2},
      {"q":"Ki moun ki premye prezidan Ayiti?","opts":["Dessalines","Toussaint","Christophe","Pétion"],"ans":0},
      {"q":"Ki koulè drapo Ayiti a?","opts":["Wouj, ble, blan","Ble ak wouj","Nwa ak wouj","Vèt ak wouj"],"ans":1},
    ],
    "medium": [
      {"q":"Ki moun ki kondui seremoni Bwa Kayiman an?","opts":["Boukman","Toussaint","Biassou","Jean-François"],"ans":0},
      {"q":"Ki batay ki deside endepandans Ayiti?","opts":["Batay Vetiyè","Batay Ravin-a-Couleuvre","Batay Lakrèt-a-Pierrot","Batay Bwa Kayiman"],"ans":0},
      {"q":"Ki ane tranblemantè 2010 la te fèt?","opts":["12 janvye 2010","10 janvye 2010","15 janvye 2010","20 janvye 2010"],"ans":0},
      {"q":"Ki grann rivyè ki travèse Pòtoprens?","opts":["Rivyè Artibonit","Rivyè Grise","Rivyè Blanche","Rivyè Péligre"],"ans":1},
      {"q":"Ki plant medisin ki rele 'cha-cha' Ayiti?","opts":["Alove vera","Asòsye","Mòng","Lémong grass"],"ans":1},
    ],
    "hard": [
      {"q":"Ki ane Ayiti te peye ranson bay Frannce?","opts":["1804-1838","1825-1947","1810-1900","1838-1915"],"ans":1},
      {"q":"Ki gouvènman ki siyen trete Ryswick la?","opts":["Frannce ak Ris","Frannce ak Lèspay","Frannce ak Angletè","Frannce ak Pòtigal"],"ans":1},
      {"q":"Ki okipasyon ki te kòmanse 1915 an Ayiti?","opts":["Frannce","Angletè","Etazini","Lèspay"],"ans":2},
      {"q":"Ki moun ki ekri 'Gouverneurs de la Rosée'?","opts":["Duraciné Vaval","Jacques Roumain","Jean Price-Mars","Oswald Durand"],"ans":1},
      {"q":"Ki ane konstitisyon 1987 la te vote?","opts":["29 mas 1987","29 fevriye 1987","10 janvye 1987","18 septanm 1987"],"ans":0},
    ],
  },
}

# ── DB ────────────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL,
            category TEXT NOT NULL, difficulty TEXT NOT NULL,
            correct INTEGER NOT NULL, wrong INTEGER NOT NULL,
            time_elapsed INTEGER NOT NULL, played_at TEXT NOT NULL)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY, category TEXT NOT NULL, difficulty TEXT NOT NULL,
            name TEXT NOT NULL, q_indices TEXT NOT NULL,
            current INTEGER DEFAULT 0, score INTEGER DEFAULT 0,
            correct INTEGER DEFAULT 0, wrong INTEGER DEFAULT 0,
            created_at TEXT NOT NULL)''')
        conn.commit()

def make_token():
    return hashlib.sha256(os.urandom(32)).hexdigest()[:32]

def strip_ans(q):
    return {"q": q["q"], "opts": q["opts"]}

# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_game():
    data = request.get_json() or {}
    cat  = data.get('category','')
    diff = data.get('difficulty','easy')
    name = data.get('name','').strip()[:30]
    if not name:
        return jsonify({'error':'Non obligatwa'}), 400
    if cat not in QUESTIONS or diff not in QUESTIONS[cat]:
        return jsonify({'error':'Kategori invalid'}), 400

    pool    = QUESTIONS[cat][diff]
    indices = list(range(len(pool)))
    random.shuffle(indices)
    indices = indices[:min(10, len(pool))]
    token   = make_token()

    with get_db() as conn:
        conn.execute('''INSERT INTO sessions
            (token,category,difficulty,name,q_indices,current,score,correct,wrong,created_at)
            VALUES(?,?,?,?,?,0,0,0,0,?)''',
            (token,cat,diff,name,','.join(map(str,indices)),datetime.utcnow().isoformat()))
        conn.commit()

    return jsonify({'token':token,'total':len(indices),
                    'question':strip_ans(pool[indices[0]]),'q_num':1})

@app.route('/api/answer', methods=['POST'])
def submit_answer():
    data   = request.get_json() or {}
    token  = data.get('token','')
    ans_i  = data.get('answer')

    with get_db() as conn:
        row = conn.execute('SELECT * FROM sessions WHERE token=?',(token,)).fetchone()
        if not row:
            return jsonify({'error':'Sesyon invalid'}), 400

        cat,diff  = row['category'], row['difficulty']
        indices   = list(map(int, row['q_indices'].split(',')))
        cur       = row['current']
        score     = row['score']
        correct_c = row['correct']
        wrong_c   = row['wrong']
        total     = len(indices)

        pool    = QUESTIONS[cat][diff]
        cur_q   = pool[indices[cur]]
        correct = cur_q['ans']
        ok      = (ans_i == correct)
        pts     = {'hard':3,'medium':2,'easy':1}.get(diff,1) if ok else 0

        score += pts
        if ok: correct_c += 1
        else:  wrong_c   += 1
        nxt = cur + 1

        conn.execute('UPDATE sessions SET current=?,score=?,correct=?,wrong=? WHERE token=?',
                     (nxt,score,correct_c,wrong_c,token))
        conn.commit()

    result = {
        'correct': ok, 'correct_answer': correct,
        'correct_text': cur_q['opts'][correct],
        'pts': pts, 'score': score,
        'done': nxt >= total, 'q_num': nxt+1, 'total': total
    }
    if nxt < total:
        result['question'] = strip_ans(pool[indices[nxt]])
    return jsonify(result)

@app.route('/api/finish', methods=['POST'])
def finish_game():
    data  = request.get_json() or {}
    token = data.get('token','')
    elapsed = int(data.get('time_elapsed', 0))

    with get_db() as conn:
        row = conn.execute('SELECT * FROM sessions WHERE token=?',(token,)).fetchone()
        if not row:
            return jsonify({'error':'Sesyon invalid'}), 400
        conn.execute('''INSERT INTO scores
            (name,score,total,category,difficulty,correct,wrong,time_elapsed,played_at)
            VALUES(?,?,?,?,?,?,?,?,?)''',
            (row['name'], row['score'],
             len(row['q_indices'].split(',')),
             row['category'], row['difficulty'],
             row['correct'], row['wrong'],
             elapsed, datetime.utcnow().isoformat()))
        conn.execute('DELETE FROM sessions WHERE token=?',(token,))
        conn.commit()

    return jsonify({'ok':True,'final_score':row['score']})

@app.route('/api/leaderboard')
def leaderboard():
    with get_db() as conn:
        rows = conn.execute('''SELECT name,score,total,category,difficulty,played_at
            FROM scores ORDER BY score DESC,correct DESC,time_elapsed ASC LIMIT 20
        ''').fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
