"""Textos de la pantalla de VoxBridge en los 8 idiomas.

La pantalla sale en el idioma que elegís en "Yo hablo en". La clave de cada texto es el texto en español tal cual
está en el programa: si un texto no está acá, se muestra en español.
"""
from __future__ import annotations

COLUMNAS = ("en", "fr", "pt", "de", "zh", "ja", "hi")

# nombre de cada idioma escrito en el idioma de la pantalla: (Nombre, como va dentro de una frase)
NOMBRES = {
    "es": {"es": ("Español", "español"), "en": ("Inglés", "inglés"), "fr": ("Francés", "francés"),
           "pt": ("Portugués", "portugués"), "de": ("Alemán", "alemán"), "zh": ("Chino", "chino"),
           "ja": ("Japonés", "japonés"), "hi": ("Hindi", "hindi")},
    "en": {"es": ("Spanish", "Spanish"), "en": ("English", "English"), "fr": ("French", "French"),
           "pt": ("Portuguese", "Portuguese"), "de": ("German", "German"), "zh": ("Chinese", "Chinese"),
           "ja": ("Japanese", "Japanese"), "hi": ("Hindi", "Hindi")},
    "fr": {"es": ("Espagnol", "espagnol"), "en": ("Anglais", "anglais"), "fr": ("Français", "français"),
           "pt": ("Portugais", "portugais"), "de": ("Allemand", "allemand"), "zh": ("Chinois", "chinois"),
           "ja": ("Japonais", "japonais"), "hi": ("Hindi", "hindi")},
    "pt": {"es": ("Espanhol", "espanhol"), "en": ("Inglês", "inglês"), "fr": ("Francês", "francês"),
           "pt": ("Português", "português"), "de": ("Alemão", "alemão"), "zh": ("Chinês", "chinês"),
           "ja": ("Japonês", "japonês"), "hi": ("Hindi", "hindi")},
    "de": {"es": ("Spanisch", "Spanisch"), "en": ("Englisch", "Englisch"), "fr": ("Französisch", "Französisch"),
           "pt": ("Portugiesisch", "Portugiesisch"), "de": ("Deutsch", "Deutsch"), "zh": ("Chinesisch", "Chinesisch"),
           "ja": ("Japanisch", "Japanisch"), "hi": ("Hindi", "Hindi")},
    "zh": {"es": ("西班牙语", "西班牙语"), "en": ("英语", "英语"), "fr": ("法语", "法语"), "pt": ("葡萄牙语", "葡萄牙语"),
           "de": ("德语", "德语"), "zh": ("中文", "中文"), "ja": ("日语", "日语"), "hi": ("印地语", "印地语")},
    "ja": {"es": ("スペイン語", "スペイン語"), "en": ("英語", "英語"), "fr": ("フランス語", "フランス語"),
           "pt": ("ポルトガル語", "ポルトガル語"), "de": ("ドイツ語", "ドイツ語"), "zh": ("中国語", "中国語"),
           "ja": ("日本語", "日本語"), "hi": ("ヒンディー語", "ヒンディー語")},
    "hi": {"es": ("स्पेनिश", "स्पेनिश"), "en": ("अंग्रेज़ी", "अंग्रेज़ी"), "fr": ("फ़्रेंच", "फ़्रेंच"),
           "pt": ("पुर्तगाली", "पुर्तगाली"), "de": ("जर्मन", "जर्मन"), "zh": ("चीनी", "चीनी"),
           "ja": ("जापानी", "जापानी"), "hi": ("हिंदी", "हिंदी")},
}

# español: (inglés, francés, portugués, alemán, chino, japonés, hindi)
_T = {
    "Tu voz, sin fronteras.": (
        "Your voice, without borders.", "Votre voix, sans frontières.", "Sua voz, sem fronteiras.",
        "Deine Stimme, ohne Grenzen.", "你的声音，无国界。", "あなたの声に、国境はない。", "आपकी आवाज़, बिना सरहदों के।"),
    # diseños
    "Un botón grande para arrancar y los modos a la izquierda.": (
        "One big button to start, with the modes on the left.", "Un grand bouton pour démarrer et les modes à gauche.",
        "Um botão grande para começar e os modos à esquerda.", "Ein großer Startknopf und die Modi links.",
        "一个大按钮启动，模式在左侧。", "大きな開始ボタンと、左側にモード。", "शुरू करने के लिए एक बड़ा बटन और बाईं ओर मोड।"),
    "Ida y vuelta": ("Back and forth", "Aller-retour", "Ida e volta", "Hin und zurück", "往返", "行き来", "आना-जाना"),
    "Inicio con tarjetas de colores: tocás una y arranca.": (
        "Colorful cards on the home screen: tap one to start.",
        "Des cartes colorées à l'accueil : touchez-en une pour démarrer.",
        "Início com cartões coloridos: toque em um e começa.", "Bunte Karten auf dem Start: eine antippen und los.",
        "首页彩色卡片：点一下就开始。", "ホームにカラフルなカード：タップで開始。", "होम पर रंगीन कार्ड: एक पर टैप करें और शुरू।"),
    "Panel sobre la reunión": ("Panel over the meeting", "Panneau sur la réunion", "Painel sobre a reunião",
                               "Panel über dem Meeting", "会议悬浮面板", "会議の上のパネル", "मीटिंग के ऊपर पैनल"),
    "Una ventanita que flota arriba de Teams, Zoom o Meet.": (
        "A small window that floats over Teams, Zoom or Meet.",
        "Une petite fenêtre qui flotte au-dessus de Teams, Zoom ou Meet.",
        "Uma janelinha que flutua sobre o Teams, Zoom ou Meet.",
        "Ein kleines Fenster, das über Teams, Zoom oder Meet schwebt.",
        "浮在 Teams、Zoom 或 Meet 上方的小窗口。", "Teams、Zoom、Meet の上に浮かぶ小さなウィンドウ。",
        "एक छोटी विंडो जो Teams, Zoom या Meet के ऊपर रहती है।"),
    "Diseño": ("Design", "Design", "Design", "Design", "外观", "デザイン", "डिज़ाइन"),
    "Elegí cómo querés verlo. Funciona igual en los tres.": (
        "Choose how you want it to look. All three work the same.",
        "Choisissez l'apparence. Les trois fonctionnent pareil.",
        "Escolha como quer ver. Os três funcionam igual.",
        "Wähle, wie es aussehen soll. Alle drei funktionieren gleich.",
        "选择你喜欢的外观，三种功能相同。", "見た目を選べます。3つとも機能は同じです。",
        "चुनें कि कैसा दिखे। तीनों एक जैसे काम करते हैं।"),
    # modos
    "Reunión en vivo": ("Live meeting", "Réunion en direct", "Reunião ao vivo", "Live-Meeting", "实时会议",
                        "ライブ会議", "लाइव मीटिंग"),
    "Hablás y escuchás traducido": ("Speak and hear it translated", "Parlez et écoutez traduit",
                                    "Fale e ouça traduzido", "Sprechen und übersetzt hören", "说话并听到翻译",
                                    "話して、翻訳を聞く", "बोलें और अनुवाद सुनें"),
    "Solo escuchar": ("Listen only", "Écouter seulement", "Só ouvir", "Nur zuhören", "只听", "聞くだけ", "सिर्फ़ सुनें"),
    "Te llega en {mi}": ("You hear it in {mi}", "Vous l'entendez en {mi}", "Você ouve em {mi}",
                         "Du hörst es auf {mi}", "你听到的是{mi}", "{mi}で聞こえます", "आपको {mi} में सुनाई देगा"),
    "Solo hablar": ("Speak only", "Parler seulement", "Só falar", "Nur sprechen", "只说", "話すだけ", "सिर्फ़ बोलें"),
    "Salís en {n}": ("They hear you in {n}", "On vous entend en {n}", "Ouvem você em {n}", "Man hört dich auf {n}",
                     "对方听到{n}", "相手には{n}で届きます", "आप {n} में सुनाई देंगे"),
    "Hablás en {mi} y te escuchan en {n}. Lo que dicen en {n} te llega en {mi} a los auriculares.": (
        "You speak {mi} and they hear you in {n}. What they say in {n} reaches your headphones in {mi}.",
        "Vous parlez {mi} et on vous entend en {n}. Ce qui se dit en {n} vous arrive en {mi} dans le casque.",
        "Você fala {mi} e ouvem você em {n}. O que dizem em {n} chega em {mi} nos seus fones.",
        "Du sprichst {mi} und man hört dich auf {n}. Was auf {n} gesagt wird, hörst du auf {mi} im Kopfhörer.",
        "你说{mi}，对方听到{n}。对方说的{n}会以{mi}传到你的耳机。",
        "あなたは{mi}で話し、相手には{n}で届きます。{n}の発言は{mi}でヘッドホンに届きます。",
        "आप {mi} में बोलते हैं और वे आपको {n} में सुनते हैं। {n} में कही बातें आपके हेडफ़ोन में {mi} में आती हैं।"),
    "Lo que dicen en {n} en la reunión te llega en {mi} a los auriculares. Tu micrófono no se toca.": (
        "What the meeting says in {n} reaches your headphones in {mi}. Your microphone isn't used.",
        "Ce que la réunion dit en {n} vous arrive en {mi} dans le casque. Votre micro n'est pas utilisé.",
        "O que dizem em {n} na reunião chega em {mi} nos seus fones. Seu microfone não é usado.",
        "Was im Meeting auf {n} gesagt wird, hörst du auf {mi} im Kopfhörer. Dein Mikrofon bleibt aus.",
        "会议中的{n}会以{mi}传到你的耳机。不使用你的麦克风。",
        "会議の{n}の発言が{mi}でヘッドホンに届きます。マイクは使いません。",
        "मीटिंग में {n} में कही बातें आपके हेडफ़ोन में {mi} में आती हैं। आपका माइक इस्तेमाल नहीं होता।"),
    "Hablás en {mi} y en la reunión te escuchan en {n}, con una voz natural.": (
        "You speak {mi} and the meeting hears you in {n}, with a natural voice.",
        "Vous parlez {mi} et la réunion vous entend en {n}, avec une voix naturelle.",
        "Você fala {mi} e na reunião ouvem você em {n}, com uma voz natural.",
        "Du sprichst {mi} und im Meeting hört man dich auf {n}, mit natürlicher Stimme.",
        "你说{mi}，会议里听到的是自然声音的{n}。", "あなたは{mi}で話し、会議では自然な声の{n}で届きます。",
        "आप {mi} में बोलते हैं और मीटिंग में आपको प्राकृतिक आवाज़ में {n} में सुना जाता है।"),
    # pestañas
    "Inicio": ("Home", "Accueil", "Início", "Start", "首页", "ホーム", "होम"),
    "Conversación": ("Conversation", "Conversation", "Conversa", "Gespräch", "对话", "会話", "बातचीत"),
    "Traductor de texto": ("Text translator", "Traducteur de texte", "Tradutor de texto", "Textübersetzer",
                           "文本翻译", "テキスト翻訳", "टेक्स्ट अनुवादक"),
    "Voces": ("Voices", "Voix", "Vozes", "Stimmen", "语音", "音声", "आवाज़ें"),
    "Ajustes": ("Settings", "Réglages", "Ajustes", "Einstellungen", "设置", "設定", "सेटिंग्स"),
    # inicio (Launcher)
    "Cargando…": ("Loading…", "Chargement…", "Carregando…", "Wird geladen…", "加载中…", "読み込み中…",
                  "लोड हो रहा है…"),
    "Modos": ("Modes", "Modes", "Modos", "Modi", "模式", "モード", "मोड"),
    "Escribís y se traduce": ("Type and it's translated", "Écrivez, c'est traduit", "Escreva e é traduzido",
                              "Schreiben und übersetzen", "输入即翻译", "入力して翻訳", "लिखें और अनुवाद पाएं"),
    "Voz en {n}": ("Voice in {n}", "Voix en {n}", "Voz em {n}", "Stimme auf {n}", "{n}语音", "{n}の音声",
                   "{n} में आवाज़"),
    "Todavía nada": ("Nothing yet", "Rien pour l'instant", "Nada ainda", "Noch nichts", "还没有内容", "まだありません",
                     "अभी कुछ नहीं"),
    "Cuando arranques, acá vas a ver la última frase traducida.": (
        "When you start, the last translated sentence shows up here.",
        "Quand vous démarrez, la dernière phrase traduite apparaît ici.",
        "Quando começar, a última frase traduzida aparece aqui.",
        "Sobald du startest, siehst du hier den letzten übersetzten Satz.",
        "开始后，最新翻译的句子会显示在这里。", "開始すると、最後に翻訳された文がここに表示されます。",
        "शुरू करने पर आख़िरी अनुवादित वाक्य यहाँ दिखेगा।"),
    "Estado": ("Status", "État", "Status", "Status", "状态", "状態", "स्थिति"),
    "Hablo": ("I speak", "Je parle", "Eu falo", "Ich spreche", "我说", "話す", "मैं बोलूँ"),
    "Escucho": ("I listen", "J'écoute", "Eu ouço", "Ich höre", "我听", "聞く", "मैं सुनूँ"),
    "Te escuchan en {n}": ("They hear you in {n}", "On vous entend en {n}", "Ouvem você em {n}",
                           "Man hört dich auf {n}", "对方听到{n}", "相手には{n}で届きます", "वे आपको {n} में सुनते हैं"),
    "Detenido": ("Stopped", "Arrêté", "Parado", "Gestoppt", "已停止", "停止中", "रुका हुआ"),
    ", tardó {s} s": (", took {s} s", ", en {s} s", ", levou {s} s", ", dauerte {s} s", "，用时 {s} 秒", "、{s} 秒",
                      ", {s} सेकंड लगे"),
    "Placa de video": ("Graphics card", "Carte graphique", "Placa de vídeo", "Grafikkarte", "显卡",
                       "グラフィックカード", "ग्राफ़िक्स कार्ड"),
    "Sin placa de video": ("No graphics card", "Pas de carte graphique", "Sem placa de vídeo", "Keine Grafikkarte",
                           "没有显卡", "グラフィックカードなし", "ग्राफ़िक्स कार्ड नहीं"),
    "Traduce en poco más de un segundo": (
        "Translates in just over a second", "Traduit en un peu plus d'une seconde", "Traduz em pouco mais de um segundo",
        "Übersetzt in gut einer Sekunde", "一秒多一点就能翻译", "1秒ちょっとで翻訳", "एक सेकंड से थोड़ा ज़्यादा में अनुवाद"),
    "Usa el procesador: anda, pero más lento": (
        "Uses the processor: it works, but slower", "Utilise le processeur : ça marche, mais plus lentement",
        "Usa o processador: funciona, mas mais devagar", "Nutzt den Prozessor: geht, aber langsamer",
        "使用处理器：能用，但较慢", "プロセッサを使用：動きますが遅めです", "प्रोसेसर से चलता है: काम करता है, पर धीमा"),
    "Cable virtual conectado": ("Virtual cable connected", "Câble virtuel connecté", "Cabo virtual conectado",
                                "Virtuelles Kabel verbunden", "虚拟线缆已连接", "仮想ケーブル接続済み", "वर्चुअल केबल जुड़ा है"),
    "Falta el cable virtual": ("Virtual cable missing", "Câble virtuel manquant", "Falta o cabo virtual",
                               "Virtuelles Kabel fehlt", "缺少虚拟线缆", "仮想ケーブルがありません", "वर्चुअल केबल नहीं है"),
    "La reunión escucha tu voz traducida": (
        "The meeting hears your translated voice", "La réunion entend votre voix traduite",
        "A reunião ouve sua voz traduzida", "Das Meeting hört deine übersetzte Stimme", "会议能听到你翻译后的声音",
        "会議に翻訳された声が届きます", "मीटिंग आपकी अनुवादित आवाज़ सुनती है"),
    "Instalalo con el instalador para que te escuchen": (
        "Install it with the installer so they can hear you", "Installez-le avec l'installateur pour qu'on vous entende",
        "Instale com o instalador para ouvirem você", "Installiere es mit dem Installer, damit man dich hört",
        "用安装程序安装后对方才能听到你", "インストーラーで入れると相手に届きます", "इंस्टॉलर से इंस्टॉल करें ताकि वे आपको सुन सकें"),
    "CARGANDO…": ("LOADING…", "CHARGEMENT…", "CARREGANDO…", "LÄDT…", "加载中…", "読み込み中…", "लोड हो रहा है…"),
    "DETENER": ("STOP", "ARRÊTER", "PARAR", "STOPP", "停止", "停止", "रोकें"),
    "INICIAR": ("START", "DÉMARRER", "INICIAR", "STARTEN", "开始", "開始", "शुरू करें"),
    # inicio (tarjetas)
    "Hablás y escuchás, cada uno en su idioma": (
        "You speak and listen, each in their own language", "Vous parlez et écoutez, chacun dans sa langue",
        "Fala e ouve, cada um no seu idioma", "Sprechen und hören, jeder in seiner Sprache", "说与听，各用自己的语言",
        "話して聞く、それぞれの言語で", "बोलें और सुनें, हर कोई अपनी भाषा में"),
    "Lo que dicen en {n}, en tus auriculares": (
        "What they say in {n}, in your headphones", "Ce qui se dit en {n}, dans votre casque",
        "O que dizem em {n}, nos seus fones", "Was auf {n} gesagt wird, im Kopfhörer", "{n}的内容，传到你的耳机",
        "{n}の発言をヘッドホンへ", "{n} में कही बातें, आपके हेडफ़ोन में"),
    "Te escuchan en {n} con una voz natural": (
        "They hear you in {n} with a natural voice", "On vous entend en {n} avec une voix naturelle",
        "Ouvem você em {n} com uma voz natural", "Man hört dich auf {n} mit natürlicher Stimme", "对方听到自然声音的{n}",
        "自然な声の{n}で相手に届きます", "वे आपको प्राकृतिक आवाज़ में {n} में सुनते हैं"),
    "Escribir": ("Write", "Écrire", "Escrever", "Schreiben", "输入", "書く", "लिखें"),
    "Escribís, se traduce y lo decís en la reunión": (
        "Type, it's translated and said in the meeting", "Écrivez, c'est traduit et dit dans la réunion",
        "Escreva, é traduzido e dito na reunião", "Schreiben, übersetzen und im Meeting sagen", "输入、翻译并在会议中说出",
        "入力して翻訳し、会議で話す", "लिखें, अनुवाद हो और मीटिंग में बोला जाए"),
    "Texto": ("Text", "Texte", "Texto", "Text", "文本", "テキスト", "टेक्स्ट"),
    "Lo que se dijo hoy": ("What was said today", "Ce qui s'est dit aujourd'hui", "O que foi dito hoje",
                           "Was heute gesagt wurde", "今天的对话", "今日の会話", "आज क्या कहा गया"),
    "Probar voces": ("Try voices", "Essayer les voix", "Testar vozes", "Stimmen testen", "试听语音", "音声を試す",
                     "आवाज़ें आज़माएँ"),
    "Micrófono y auriculares": ("Microphone and headphones", "Micro et casque", "Microfone e fones",
                                "Mikrofon und Kopfhörer", "麦克风和耳机", "マイクとヘッドホン", "माइक और हेडफ़ोन"),
    "Buen día": ("Good morning", "Bonjour", "Bom dia", "Guten Morgen", "早上好", "おはようございます", "सुप्रभात"),
    "Buenas tardes": ("Good afternoon", "Bon après-midi", "Boa tarde", "Guten Tag", "下午好", "こんにちは", "नमस्कार"),
    "Buenas noches": ("Good evening", "Bonsoir", "Boa noite", "Guten Abend", "晚上好", "こんばんは", "शुभ संध्या"),
    "{saludo}, ¿arrancamos?": ("{saludo}, shall we start?", "{saludo}, on commence ?", "{saludo}, vamos começar?",
                               "{saludo}, legen wir los?", "{saludo}，开始吧？", "{saludo}、始めましょうか？",
                               "{saludo}, शुरू करें?"),
    "Empezá con un toque": ("Start with one tap", "Démarrez d'un geste", "Comece com um toque", "Mit einem Tipp starten",
                            "一键开始", "ワンタップで開始", "एक टैप में शुरू करें"),
    ", traduciendo ahora": (", translating now", ", traduction en cours", ", traduzindo agora", ", übersetzt gerade",
                            "，正在翻译", "、翻訳中", ", अभी अनुवाद हो रहा है"),
    "Traduciendo ahora": ("Translating now", "Traduction en cours", "Traduzindo agora", "Übersetzt gerade", "正在翻译",
                          "翻訳中", "अभी अनुवाद हो रहा है"),
    "Todavía no arrancaste": ("You haven't started yet", "Pas encore démarré", "Você ainda não começou",
                              "Noch nicht gestartet", "还没开始", "まだ開始していません", "अभी शुरू नहीं किया"),
    "Te escucho, hablá cuando quieras.": (
        "I'm listening, speak whenever you want.", "Je vous écoute, parlez quand vous voulez.",
        "Estou ouvindo, fale quando quiser.", "Ich höre zu, sprich, wann du willst.", "我在听，随时可以说。",
        "聞いています。いつでも話してください。", "मैं सुन रहा हूँ, जब चाहें बोलें।"),
    "Tocá una tarjeta para empezar.": ("Tap a card to start.", "Touchez une carte pour démarrer.",
                                       "Toque em um cartão para começar.", "Tippe auf eine Karte, um zu starten.",
                                       "点一张卡片开始。", "カードをタップして開始。", "शुरू करने के लिए किसी कार्ड पर टैप करें।"),
    # panel
    "Cerrar": ("Close", "Fermer", "Fechar", "Schließen", "关闭", "閉じる", "बंद करें"),
    "Abrir la ventana completa": ("Open the full window", "Ouvrir la fenêtre complète", "Abrir a janela completa",
                                  "Ganzes Fenster öffnen", "打开完整窗口", "全画面ウィンドウを開く", "पूरी विंडो खोलें"),
    "Modo claro u oscuro": ("Light or dark mode", "Mode clair ou sombre", "Modo claro ou escuro",
                            "Heller oder dunkler Modus", "浅色或深色模式", "ライト/ダークモード", "लाइट या डार्क मोड"),
    "Decirlo": ("Say it", "Le dire", "Falar", "Sagen", "说出", "話す", "बोलें"),
    "Escribí en {mi} y se dice en {n} en la reunión.": (
        "Type in {mi} and it's said in {n} in the meeting.", "Écrivez en {mi}, c'est dit en {n} dans la réunion.",
        "Escreva em {mi} e é dito em {n} na reunião.", "Schreib auf {mi}, im Meeting wird es auf {n} gesagt.",
        "用{mi}输入，会议中会说{n}。", "{mi}で入力すると、会議では{n}で話します。",
        "{mi} में लिखें, मीटिंग में {n} में बोला जाएगा।"),
    "Sin internet, todo en tu PC": ("No internet, all on your PC", "Sans internet, tout sur votre PC",
                                    "Sem internet, tudo no seu PC", "Ohne Internet, alles auf deinem PC",
                                    "无需联网，全部在你的电脑上", "ネット不要、すべてPC内で", "इंटरनेट नहीं, सब आपके पीसी पर"),
    "Lo último que se dijo": ("Last thing said", "Dernière phrase", "O último que foi dito", "Zuletzt gesagt",
                              "最近一句", "最後の発言", "आख़िरी बात"),
    "Prendé Hablo o Escucho para empezar.": (
        "Turn on I speak or I listen to start.", "Activez Je parle ou J'écoute pour démarrer.",
        "Ligue Eu falo ou Eu ouço para começar.", "Schalte Ich spreche oder Ich höre ein, um zu starten.",
        "打开“我说”或“我听”开始。", "「話す」か「聞く」をオンにして開始。",
        "शुरू करने के लिए \"मैं बोलूँ\" या \"मैं सुनूँ\" चालू करें।"),
    "Tardó {s} s": ("Took {s} s", "{s} s", "Levou {s} s", "Dauerte {s} s", "用时 {s} 秒", "{s} 秒", "{s} सेकंड लगे"),
    "Elegí el cable de la reunión en Ajustes.": (
        "Choose the meeting cable in Settings.", "Choisissez le câble de la réunion dans Réglages.",
        "Escolha o cabo da reunião em Ajustes.", "Wähle das Meeting-Kabel in den Einstellungen.",
        "请在设置中选择会议线缆。", "設定で会議用ケーブルを選んでください。", "सेटिंग्स में मीटिंग केबल चुनें।"),
    "Diciendo: {t}": ("Saying: {t}", "Je dis : {t}", "Falando: {t}", "Sage: {t}", "正在说：{t}", "話しています：{t}",
                      "बोल रहा है: {t}"),
    "Dicho: {t}": ("Said: {t}", "Dit : {t}", "Dito: {t}", "Gesagt: {t}", "已说：{t}", "話しました：{t}",
                   "बोला गया: {t}"),
    "Error: {t}": ("Error: {t}", "Erreur : {t}", "Erro: {t}", "Fehler: {t}", "错误：{t}", "エラー：{t}", "त्रुटि: {t}"),
    # conversación
    "Borrar todo": ("Clear all", "Tout effacer", "Apagar tudo", "Alles löschen", "全部清除", "すべて消去", "सब मिटाएँ"),
    "Lo que dijiste y lo que te dijeron, con su traducción.": (
        "What you said and what was said to you, with the translation.",
        "Ce que vous avez dit et ce qu'on vous a dit, avec la traduction.",
        "O que você disse e o que te disseram, com a tradução.",
        "Was du gesagt hast und was dir gesagt wurde, mit Übersetzung.",
        "你说的和别人对你说的，附翻译。", "あなたの発言と相手の発言、翻訳つき。", "आपने क्या कहा और आपसे क्या कहा गया, अनुवाद के साथ।"),
    "Vos": ("You", "Vous", "Você", "Du", "你", "あなた", "आप"),
    "Reunión": ("Meeting", "Réunion", "Reunião", "Meeting", "会议", "会議", "मीटिंग"),
    "   tardó {s} s": ("   took {s} s", "   {s} s", "   levou {s} s", "   dauerte {s} s", "   用时 {s} 秒", "   {s} 秒",
                       "   {s} सेकंड लगे"),
    # traductor de texto
    "Invertir": ("Swap", "Inverser", "Inverter", "Tauschen", "互换", "入れ替え", "उलटें"),
    "Escribí o pegá el texto y tocá Traducir (o Ctrl+Enter).": (
        "Type or paste the text and tap Translate (or Ctrl+Enter).",
        "Écrivez ou collez le texte et touchez Traduire (ou Ctrl+Entrée).",
        "Escreva ou cole o texto e toque em Traduzir (ou Ctrl+Enter).",
        "Text schreiben oder einfügen und Übersetzen tippen (oder Strg+Enter).",
        "输入或粘贴文本，然后点“翻译”（或 Ctrl+Enter）。", "テキストを入力または貼り付けて「翻訳」(Ctrl+Enter)。",
        "टेक्स्ट लिखें या चिपकाएँ और अनुवाद करें दबाएँ (या Ctrl+Enter)।"),
    "Traducir": ("Translate", "Traduire", "Traduzir", "Übersetzen", "翻译", "翻訳", "अनुवाद करें"),
    "Borrar": ("Clear", "Effacer", "Apagar", "Löschen", "清除", "消去", "मिटाएँ"),
    "Copiar traducción": ("Copy translation", "Copier la traduction", "Copiar tradução", "Übersetzung kopieren",
                          "复制翻译", "翻訳をコピー", "अनुवाद कॉपी करें"),
    "Escuchar": ("Listen", "Écouter", "Ouvir", "Anhören", "收听", "聞く", "सुनें"),
    "Decirlo en la reunión": ("Say it in the meeting", "Le dire dans la réunion", "Falar na reunião",
                              "Im Meeting sagen", "在会议中说出", "会議で話す", "मीटिंग में बोलें"),
    "Esperá a que termine de cargar…": ("Wait until it finishes loading…", "Attendez la fin du chargement…",
                                        "Espere terminar de carregar…", "Warte, bis alles geladen ist…",
                                        "请等待加载完成…", "読み込みが終わるまでお待ちください…", "लोड होने तक रुकें…"),
    "Traduciendo…": ("Translating…", "Traduction…", "Traduzindo…", "Übersetze…", "翻译中…", "翻訳中…",
                     "अनुवाद हो रहा है…"),
    "Copiado": ("Copied", "Copié", "Copiado", "Kopiert", "已复制", "コピーしました", "कॉपी हो गया"),
    "En la reunión se dice en el otro idioma: tocá Invertir.": (
        "In the meeting it's said in the other language: tap Swap.",
        "Dans la réunion, on parle l'autre langue : touchez Inverser.",
        "Na reunião se fala no outro idioma: toque em Inverter.",
        "Im Meeting wird die andere Sprache gesprochen: tippe auf Tauschen.",
        "会议中说的是另一种语言：点“互换”。", "会議ではもう一方の言語で話します：「入れ替え」をタップ。",
        "मीटिंग में दूसरी भाषा बोली जाती है: उलटें दबाएँ।"),
    "Elegí los dispositivos en Ajustes.": (
        "Choose the devices in Settings.", "Choisissez les appareils dans Réglages.",
        "Escolha os dispositivos em Ajustes.", "Wähle die Geräte in den Einstellungen.", "请在设置中选择设备。",
        "設定でデバイスを選んでください。", "सेटिंग्स में डिवाइस चुनें।"),
    "Generando voz…": ("Generating voice…", "Génération de la voix…", "Gerando voz…", "Stimme wird erzeugt…",
                       "正在生成语音…", "音声を生成中…", "आवाज़ बन रही है…"),
    "Sonando…": ("Playing…", "Lecture…", "Tocando…", "Wird abgespielt…", "正在播放…", "再生中…", "चल रहा है…"),
    # voces
    "Elegí cómo te escuchan en la reunión y cómo te llega la traducción.": (
        "Choose how the meeting hears you and how the translation reaches you.",
        "Choisissez comment la réunion vous entend et comment la traduction vous arrive.",
        "Escolha como ouvem você na reunião e como a tradução chega até você.",
        "Wähle, wie man dich im Meeting hört und wie die Übersetzung bei dir ankommt.",
        "选择会议中别人听到的声音，以及你听到翻译的声音。", "会議で届く声と、翻訳を聞く声を選びます。",
        "चुनें कि मीटिंग आपको कैसे सुने और अनुवाद आप तक कैसे पहुँचे।"),
    "Tu voz en {n}": ("Your voice in {n}", "Votre voix en {n}", "Sua voz em {n}", "Deine Stimme auf {n}",
                      "你的{n}语音", "{n}でのあなたの声", "{n} में आपकी आवाज़"),
    "La reunión es en": ("The meeting is in", "La réunion est en", "A reunião é em", "Das Meeting ist auf",
                         "会议语言", "会議の言語", "मीटिंग की भाषा"),
    "Probar": ("Try", "Essayer", "Testar", "Testen", "试听", "試す", "आज़माएँ"),
    "Así te escuchan": ("How they hear you", "Comment on vous entend", "Como ouvem você", "So hört man dich",
                        "别人听到的声音", "相手に届く声", "वे आपको ऐसे सुनते हैं"),
    "Es la voz que sale hacia la reunión cuando hablás en {mi}.": (
        "It's the voice that goes to the meeting when you speak {mi}.",
        "C'est la voix envoyée à la réunion quand vous parlez {mi}.",
        "É a voz que vai para a reunião quando você fala {mi}.",
        "Das ist die Stimme, die ins Meeting geht, wenn du {mi} sprichst.",
        "你说{mi}时，传到会议中的声音。", "{mi}で話したときに会議へ届く声です。",
        "यह वह आवाज़ है जो आपके {mi} में बोलने पर मीटिंग में जाती है।"),
    "La voz en {mi}": ("The voice in {mi}", "La voix en {mi}", "A voz em {mi}", "Die Stimme auf {mi}", "{mi}语音",
                       "{mi}の音声", "{mi} में आवाज़"),
    "Yo hablo en": ("I speak", "Je parle", "Eu falo", "Ich spreche", "我的语言", "私の言語", "मेरी भाषा"),
    "Así te llega": ("How you hear it", "Comment vous l'entendez", "Como chega para você", "So hörst du es",
                     "你听到的声音", "あなたに届く声", "आप ऐसे सुनते हैं"),
    "Es la voz que te dice en tus auriculares lo que dicen en la reunión.": (
        "It's the voice that tells you in your headphones what the meeting says.",
        "C'est la voix qui vous dit dans le casque ce qui se dit en réunion.",
        "É a voz que te diz nos fones o que dizem na reunião.",
        "Das ist die Stimme, die dir im Kopfhörer sagt, was im Meeting gesagt wird.",
        "在耳机里告诉你会议内容的声音。", "会議の発言をヘッドホンで伝える声です。",
        "यह वह आवाज़ है जो हेडफ़ोन में बताती है कि मीटिंग में क्या कहा गया।"),
    # ajustes
    "Diseño, micrófono, auriculares y el cable virtual que usa la reunión.": (
        "Design, microphone, headphones and the virtual cable the meeting uses.",
        "Design, micro, casque et le câble virtuel utilisé par la réunion.",
        "Design, microfone, fones e o cabo virtual que a reunião usa.",
        "Design, Mikrofon, Kopfhörer und das virtuelle Kabel fürs Meeting.",
        "外观、麦克风、耳机以及会议使用的虚拟线缆。", "デザイン、マイク、ヘッドホン、会議用の仮想ケーブル。",
        "डिज़ाइन, माइक, हेडफ़ोन और मीटिंग का वर्चुअल केबल।"),
    "Idiomas": ("Languages", "Langues", "Idiomas", "Sprachen", "语言", "言語", "भाषाएँ"),
    "Tu voz hacia la reunión": ("Your voice to the meeting", "Votre voix vers la réunion", "Sua voz para a reunião",
                                "Deine Stimme ins Meeting", "你传到会议的声音", "会議へのあなたの声", "मीटिंग तक आपकी आवाज़"),
    "Micrófono": ("Microphone", "Micro", "Microfone", "Mikrofon", "麦克风", "マイク", "माइक"),
    "Salida a la reunión": ("Output to the meeting", "Sortie vers la réunion", "Saída para a reunião",
                            "Ausgabe ins Meeting", "输出到会议", "会議への出力", "मीटिंग का आउटपुट"),
    "Escucharme en": ("Hear myself on", "M'entendre sur", "Me ouvir em", "Mich hören auf", "监听设备",
                      "自分の声を聞く", "ख़ुद को सुनें"),
    "En Teams, Zoom o Meet elegí como micrófono CABLE Output.": (
        "In Teams, Zoom or Meet, choose CABLE Output as the microphone.",
        "Dans Teams, Zoom ou Meet, choisissez CABLE Output comme micro.",
        "No Teams, Zoom ou Meet, escolha CABLE Output como microfone.",
        "Wähle in Teams, Zoom oder Meet CABLE Output als Mikrofon.",
        "在 Teams、Zoom 或 Meet 中把麦克风选为 CABLE Output。", "Teams・Zoom・Meet でマイクに CABLE Output を選びます。",
        "Teams, Zoom या Meet में माइक के रूप में CABLE Output चुनें।"),
    "La reunión hacia vos": ("The meeting to you", "La réunion vers vous", "A reunião para você", "Das Meeting zu dir",
                             "会议传给你", "会議からあなたへ", "मीटिंग से आप तक"),
    "Auriculares": ("Headphones", "Casque", "Fones", "Kopfhörer", "耳机", "ヘッドホン", "हेडफ़ोन"),
    "No hay que tocar nada en la reunión: el traductor escucha lo que suena en tus auriculares y te lo dice en {mi}. "
    "Usá auriculares.": (
        "Nothing to change in the meeting: the translator listens to what plays in your headphones and tells you in "
        "{mi}. Use headphones.",
        "Rien à changer dans la réunion : le traducteur écoute ce qui passe dans votre casque et vous le dit en {mi}. "
        "Utilisez un casque.",
        "Não precisa mexer em nada na reunião: o tradutor ouve o que toca nos seus fones e te diz em {mi}. Use fones.",
        "Im Meeting musst du nichts ändern: Der Übersetzer hört, was in deinem Kopfhörer läuft, und sagt es dir auf "
        "{mi}. Nutze Kopfhörer.",
        "会议中无需任何设置：翻译器会听耳机里的声音，并用{mi}告诉你。请使用耳机。",
        "会議側の設定は不要です。ヘッドホンの音を聞き取り、{mi}で伝えます。ヘッドホンを使ってください。",
        "मीटिंग में कुछ बदलना नहीं है: अनुवादक आपके हेडफ़ोन की आवाज़ सुनकर आपको {mi} में बताता है। हेडफ़ोन इस्तेमाल करें।"),
    "Motor": ("Engine", "Moteur", "Motor", "Engine", "引擎", "エンジン", "इंजन"),
    "Modelo de oído": ("Listening model", "Modèle d'écoute", "Modelo de escuta", "Hörmodell", "识别模型",
                       "聞き取りモデル", "सुनने का मॉडल"),
    "Recargar": ("Reload", "Recharger", "Recarregar", "Neu laden", "重新加载", "再読み込み", "फिर से लोड करें"),
    "Buscar dispositivos de nuevo": ("Search devices again", "Rechercher les appareils", "Buscar dispositivos de novo",
                                     "Geräte neu suchen", "重新搜索设备", "デバイスを再検索", "डिवाइस फिर से खोजें"),
    # estados y avisos
    "Cargando modelos…": ("Loading models…", "Chargement des modèles…", "Carregando modelos…",
                          "Modelle werden geladen…", "正在加载模型…", "モデルを読み込み中…", "मॉडल लोड हो रहे हैं…"),
    "Error al cargar": ("Loading error", "Erreur de chargement", "Erro ao carregar", "Fehler beim Laden", "加载出错",
                        "読み込みエラー", "लोड करने में त्रुटि"),
    "Listo, sin internet": ("Ready, offline", "Prêt, sans internet", "Pronto, sem internet", "Bereit, ohne Internet",
                            "就绪，无需联网", "準備完了、オフライン", "तैयार, बिना इंटरनेट"),
    "No cargó tu voz. Probá de nuevo en un rato.": (
        "Your voice didn't load. Try again in a while.", "Votre voix n'a pas chargé. Réessayez dans un moment.",
        "Sua voz não carregou. Tente de novo daqui a pouco.",
        "Deine Stimme wurde nicht geladen. Versuch es gleich nochmal.", "你的声音没有加载成功，请稍后再试。",
        "あなたの声を読み込めませんでした。しばらくしてからもう一度お試しください。",
        "आपकी आवाज़ लोड नहीं हुई। थोड़ी देर बाद फिर कोशिश करें।"),
    "Tu voz tardó demasiado en cargar.": (
        "Your voice took too long to load.", "Votre voix a mis trop de temps à charger.",
        "Sua voz demorou demais para carregar.", "Deine Stimme hat zu lange zum Laden gebraucht.",
        "你的声音加载时间过长。", "あなたの声の読み込みに時間がかかりすぎました。", "आपकी आवाज़ लोड होने में बहुत समय लगा।"),
    "Listo, con tu voz": ("Ready, with your voice", "Prêt, avec votre voix", "Pronto, com sua voz",
                          "Bereit, mit deiner Stimme", "就绪，使用你的声音", "準備完了、あなたの声で", "तैयार, आपकी आवाज़ के साथ"),
    "Cargando tu voz…": ("Loading your voice…", "Chargement de votre voix…", "Carregando sua voz…",
                         "Deine Stimme wird geladen…", "正在加载你的声音…", "あなたの声を読み込み中…",
                         "आपकी आवाज़ लोड हो रही है…"),
    "No cargó tu voz": ("Your voice didn't load", "Votre voix n'a pas chargé", "Sua voz não carregou",
                        "Deine Stimme wurde nicht geladen", "你的声音未加载", "あなたの声を読み込めません",
                        "आपकी आवाज़ लोड नहीं हुई"),
    "Tu voz": ("Your voice", "Votre voix", "Sua voz", "Deine Stimme", "你的声音", "あなたの声", "आपकी आवाज़"),
    "Probar voz": ("Try voice", "Essayer la voix", "Testar voz", "Stimme testen", "试听语音", "音声を試す",
                   "आवाज़ आज़माएँ"),
    "Elegí tus auriculares en Ajustes.": (
        "Choose your headphones in Settings.", "Choisissez votre casque dans Réglages.", "Escolha seus fones em Ajustes.",
        "Wähle deine Kopfhörer in den Einstellungen.", "请在设置中选择耳机。", "設定でヘッドホンを選んでください。",
        "सेटिंग्स में अपने हेडफ़ोन चुनें।"),
    "Faltan dispositivos": ("Missing devices", "Appareils manquants", "Faltam dispositivos", "Geräte fehlen",
                            "缺少设备", "デバイスが足りません", "डिवाइस नहीं मिले"),
    "Elegí el micrófono, los auriculares y el cable en Ajustes.": (
        "Choose the microphone, headphones and cable in Settings.",
        "Choisissez le micro, le casque et le câble dans Réglages.",
        "Escolha o microfone, os fones e o cabo em Ajustes.",
        "Wähle Mikrofon, Kopfhörer und Kabel in den Einstellungen.", "请在设置中选择麦克风、耳机和线缆。",
        "設定でマイク、ヘッドホン、ケーブルを選んでください。", "सेटिंग्स में माइक, हेडफ़ोन और केबल चुनें।"),
    "Ojo": ("Careful", "Attention", "Atenção", "Achtung", "注意", "注意", "ध्यान दें"),
    "El micrófono no puede ser un cable virtual (se arma un bucle).": (
        "The microphone can't be a virtual cable (it would create a loop).",
        "Le micro ne peut pas être un câble virtuel (cela crée une boucle).",
        "O microfone não pode ser um cabo virtual (cria um loop).",
        "Das Mikrofon darf kein virtuelles Kabel sein (sonst entsteht eine Schleife).",
        "麦克风不能是虚拟线缆（会形成回路）。", "マイクに仮想ケーブルは使えません（ループになります）。",
        "माइक वर्चुअल केबल नहीं हो सकता (लूप बन जाएगा)।"),
    "Error": ("Error", "Erreur", "Erro", "Fehler", "错误", "エラー", "त्रुटि"),
}

# cómo es cada voz (lo que va después del nombre: "Michael · hombre, natural")
_VOCES = {
    "hombre, natural (recomendada)": ("man, natural (recommended)", "homme, naturelle (recommandée)",
                                      "homem, natural (recomendada)", "Mann, natürlich (empfohlen)", "男声，自然（推荐）",
                                      "男性、自然（おすすめ）", "पुरुष, स्वाभाविक (सुझाई गई)"),
    "hombre, voz profunda": ("man, deep voice", "homme, voix profonde", "homem, voz profunda", "Mann, sonore Stimme",
                             "男声，浑厚", "男性、深い声", "पुरुष, गहरी आवाज़"),
    "hombre, grave": ("man, low", "homme, grave", "homem, grave", "Mann, tief", "男声，低沉", "男性、低め", "पुरुष, भारी"),
    "grave y rasposo": ("low and raspy", "grave et rauque", "grave e rouca", "tief und rau", "低沉沙哑", "低くしゃがれた",
                        "भारी और खुरदरी"),
    "hombre, grave y áspero": ("man, low and rough", "homme, grave et rugueux", "homem, grave e áspera",
                               "Mann, tief und kratzig", "男声，低沉粗犷", "男性、低く荒い", "पुरुष, भारी और रूखी"),
    "hombre, claro": ("man, clear", "homme, clair", "homem, clara", "Mann, klar", "男声，清晰", "男性、はっきり",
                      "पुरुष, साफ़"),
    "hombre, joven": ("man, young", "homme, jeune", "homem, jovem", "Mann, jung", "男声，年轻", "男性、若い", "पुरुष, युवा"),
    "hombre, inglés británico": ("man, British English", "homme, anglais britannique", "homem, inglês britânico",
                                 "Mann, britisches Englisch", "男声，英式英语", "男性、イギリス英語", "पुरुष, ब्रिटिश अंग्रेज़ी"),
    "hombre": ("man", "homme", "homem", "Mann", "男声", "男性", "पुरुष"),
    "hombre, voz grave": ("man, low voice", "homme, voix grave", "homem, voz grave", "Mann, tiefe Stimme",
                          "男声，嗓音低沉", "男性、低い声", "पुरुष, भारी आवाज़"),
    "mujer": ("woman", "femme", "mulher", "Frau", "女声", "女性", "महिला"),
    "hombre, Brasil": ("man, Brazil", "homme, Brésil", "homem, Brasil", "Mann, Brasilien", "男声，巴西", "男性、ブラジル",
                       "पुरुष, ब्राज़ील"),
    "mujer, Brasil": ("woman, Brazil", "femme, Brésil", "mulher, Brasil", "Frau, Brasilien", "女声，巴西", "女性、ブラジル",
                      "महिला, ब्राज़ील"),
    "Mi voz (entrenada con tu grabación)": (
        "My voice (trained on your recording)", "Ma voix (entraînée avec votre enregistrement)",
        "Minha voz (treinada com sua gravação)", "Meine Stimme (mit deiner Aufnahme trainiert)",
        "我的声音（用你的录音训练）", "私の声（あなたの録音で学習）", "मेरी आवाज़ (आपकी रिकॉर्डिंग से प्रशिक्षित)"),
}

_COD = {v[0]: k for k, v in NOMBRES["es"].items()}  # "Inglés" -> "en"
ui = "es"  # idioma de la pantalla
_inv: dict[str, str] = {}


def poner(idioma: str) -> None:
    """Cambia el idioma de la pantalla."""
    global ui, _inv
    ui = idioma if idioma in NOMBRES else "es"
    if ui == "es":
        _inv = {}
        return
    c = COLUMNAS.index(ui)
    _inv = {v[c]: k for k, v in _VOCES.items()}
    _inv.update({NOMBRES[ui][k][0]: NOMBRES["es"][k][0] for k in NOMBRES["es"]})


def T(s):
    """El texto en el idioma de la pantalla (si no hay traducción, queda como está)."""
    if ui == "es" or not isinstance(s, str) or not s:
        return s
    c = COLUMNAS.index(ui)
    if s in _T:
        return _T[s][c]
    if s in _VOCES:
        return _VOCES[s][c]
    if s in _COD:
        return NOMBRES[ui][_COD[s]][0]
    if " → " in s:
        return " → ".join(T(p) for p in s.split(" → "))
    if " · " in s:
        a, b = s.split(" · ", 1)
        return f"{a} · {T(b)}"
    return s


def a_espanol(s):
    """De lo que muestra la pantalla al valor en español con que trabaja el programa."""
    if ui == "es" or not isinstance(s, str):
        return s
    if s in _inv:
        return _inv[s]
    if " → " in s:
        return " → ".join(a_espanol(p) for p in s.split(" → "))
    if " · " in s:
        a, b = s.split(" · ", 1)
        return f"{a} · {_inv.get(b, b)}"
    return s


def nombre(codigo: str) -> tuple[str, str]:
    """(Nombre, como va en una frase) del idioma, escrito en el idioma de la pantalla."""
    return NOMBRES[ui][codigo]


def numero(x: float) -> str:
    """Un decimal, con coma o punto según el idioma de la pantalla."""
    t = f"{x:.1f}"
    return t.replace(".", ",") if ui in ("es", "fr", "pt", "de") else t
