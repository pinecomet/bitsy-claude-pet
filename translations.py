"""Translations for Bitsy and Claude Pulse.

The ten most spoken languages in the world plus Dutch. Every key is the
English text; tr(key, lang) returns the translation, or the English text when
a translation is missing. Placeholders such as {0} stay as they are.
"""

LANGUAGES = [
    ("en", "English"),
    ("zh", "中文"),
    ("hi", "हिन्दी"),
    ("es", "Español"),
    ("fr", "Français"),
    ("ar", "العربية"),
    ("bn", "বাংলা"),
    ("pt", "Português"),
    ("ru", "Русский"),
    ("ur", "اردو"),
    ("nl", "Nederlands"),
]

#        zh, hi, es, fr, ar, bn, pt, ru, ur, nl
_T = {
    # ---------- shared ----------
    "Language": ("语言", "भाषा", "Idioma", "Langue", "اللغة", "ভাষা", "Idioma", "Язык", "زبان", "Taal"),
    "Quit": ("退出", "बंद करें", "Salir", "Quitter", "خروج", "বন্ধ করুন", "Sair", "Выход", "بند کریں", "Sluiten"),
    "Screens": ("屏幕", "स्क्रीन", "Pantallas", "Écrans", "الشاشات", "স্ক্রিন", "Telas", "Экраны", "اسکرینیں", "Schermen"),
    "left": ("左", "बाएँ", "izquierda", "gauche", "يسار", "বাম", "esquerda", "слева", "بائیں", "links"),
    "right": ("右", "दाएँ", "derecha", "droite", "يمين", "ডান", "direita", "справа", "دائیں", "rechts"),
    "middle": ("中", "बीच", "centro", "milieu", "وسط", "মাঝে", "meio", "посередине", "درمیان", "midden"),
    "  - not available": ("  - 不可用", "  - उपलब्ध नहीं", "  - no disponible", "  - indisponible", "  - غير متاح", "  - উপলভ্য নয়", "  - indisponível", "  - недоступно", "  - دستیاب نہیں", "  - niet beschikbaar"),
    "Chat": ("聊天", "चैट", "Chat", "Chat", "محادثة", "চ্যাট", "Chat", "Чат", "چیٹ", "Chat"),

    # ---------- Bitsy: menu ----------
    "Come to me": ("过来", "मेरे पास आओ", "Ven aquí", "Viens ici", "تعال إليّ", "আমার কাছে এসো", "Vem cá", "Иди ко мне", "میرے پاس آؤ", "Kom naar mij"),
    "Follow my mouse": ("跟随鼠标", "माउस के पीछे चलो", "Sigue mi ratón", "Suis ma souris", "اتبع الفأرة", "মাউস অনুসরণ করো", "Siga o mouse", "Следуй за мышью", "ماؤس کے پیچھے چلو", "Volg mijn muis"),
    "Jump": ("跳", "कूदो", "Salta", "Saute", "اقفز", "লাফাও", "Pule", "Прыгни", "چھلانگ لگاؤ", "Spring"),
    "screen {0} ({1})": ("屏幕 {0}（{1}）", "स्क्रीन {0} ({1})", "pantalla {0} ({1})", "écran {0} ({1})", "الشاشة {0} ({1})", "স্ক্রিন {0} ({1})", "tela {0} ({1})", "экран {0} ({1})", "اسکرین {0} ({1})", "scherm {0} ({1})"),
    "screen 1": ("屏幕 1", "स्क्रीन 1", "pantalla 1", "écran 1", "الشاشة 1", "স্ক্রিন 1", "tela 1", "экран 1", "اسکرین 1", "scherm 1"),
    "Walk across all screens": ("在所有屏幕上走动", "सभी स्क्रीन पर घूमो", "Camina por todas las pantallas", "Marche sur tous les écrans", "تجوّل في كل الشاشات", "সব স্ক্রিনে হাঁটো", "Ande por todas as telas", "Гуляй по всем экранам", "تمام اسکرینوں پر چلو", "Loop over alle schermen"),
    "Stay on {0}": ("留在{0}", "{0} पर रहो", "Quédate en {0}", "Reste sur {0}", "ابقَ على {0}", "{0}-এ থাকো", "Fique na {0}", "Оставайся на: {0}", "{0} پر رہو", "Blijf op {0}"),
    "Visit {0}": ("去{0}看看", "{0} पर जाओ", "Visita {0}", "Va voir {0}", "زُر {0}", "{0}-এ যাও", "Visite {0}", "Загляни на: {0}", "{0} پر جاؤ", "Even naar {0}"),
    "  (I am here)": ("  （我在这里）", "  (मैं यहाँ हूँ)", "  (estoy aquí)", "  (je suis ici)", "  (أنا هنا)", "  (আমি এখানে)", "  (estou aqui)", "  (я здесь)", "  (میں یہاں ہوں)", "  (hier ben ik)"),
    "Stay here": ("待在这里", "यहीं रहो", "Quédate aquí", "Reste ici", "ابقَ هنا", "এখানে থাকো", "Fique aqui", "Стой здесь", "یہیں رہو", "Blijf hier staan"),
    "Sit down": ("坐下", "बैठ जाओ", "Siéntate", "Assieds-toi", "اجلس", "বসো", "Sente-se", "Сядь", "بیٹھ جاؤ", "Ga zitten"),
    "Wake up": ("醒来", "जागो", "Despierta", "Réveille-toi", "استيقظ", "জেগে ওঠো", "Acorde", "Проснись", "جاگ جاؤ", "Wakker worden"),
    "Go to sleep": ("去睡觉", "सो जाओ", "Duérmete", "Va dormir", "نَم", "ঘুমাও", "Vá dormir", "Спи", "سو جاؤ", "Ga slapen"),
    "Surprise me!": ("给我惊喜！", "कुछ भी करो!", "¡Sorpréndeme!", "Surprends-moi !", "فاجئني!", "অবাক করো!", "Me surpreenda!", "Удиви меня!", "حیران کرو!", "Verrassing!"),
    "Do a trick": ("表演一个", "कोई करतब करो", "Haz un truco", "Fais un tour", "قم بحركة", "একটা কৌশল দেখাও", "Faça um truque", "Покажи трюк", "کوئی کرتب دکھاؤ", "Doe een kunstje"),
    "Close all notifications": ("关闭所有通知", "सभी सूचनाएँ बंद करें", "Cerrar todas las notificaciones", "Fermer toutes les notifications", "أغلق كل الإشعارات", "সব বিজ্ঞপ্তি বন্ধ করুন", "Fechar todas as notificações", "Закрыть все уведомления", "تمام اطلاعات بند کریں", "Alle meldingen sluiten"),
    "Notifications": ("通知", "सूचनाएँ", "Notificaciones", "Notifications", "الإشعارات", "বিজ্ঞপ্তি", "Notificações", "Уведомления", "اطلاعات", "Meldingen"),
    "Only when Claude needs me": ("仅当 Claude 需要我时", "सिर्फ़ जब Claude को मेरी ज़रूरत हो", "Solo cuando Claude me necesita", "Seulement quand Claude a besoin de moi", "فقط عندما يحتاجني Claude", "শুধু যখন Claude-এর আমাকে দরকার", "Só quando o Claude precisar de mim", "Только когда я нужен Claude", "صرف جب Claude کو میری ضرورت ہو", "Alleen als Claude mij nodig heeft"),
    "Also when Claude is done": ("Claude 完成时也通知", "Claude का काम पूरा होने पर भी", "También cuando Claude termina", "Aussi quand Claude a fini", "وأيضًا عندما ينتهي Claude", "Claude শেষ করলেও", "Também quando o Claude terminar", "А также когда Claude закончил", "Claude کے ختم کرنے پر بھی", "Ook als Claude klaar is"),
    "All updates (also when Claude starts)": ("所有更新（包括 Claude 开始时）", "सभी अपडेट (Claude के शुरू करने पर भी)", "Todas las novedades (también cuando Claude empieza)", "Toutes les nouvelles (aussi quand Claude commence)", "كل التحديثات (حتى عندما يبدأ Claude)", "সব আপডেট (Claude শুরু করলেও)", "Todas as novidades (também quando o Claude começa)", "Все новости (и когда Claude начинает)", "تمام اپڈیٹس (Claude کے شروع کرنے پر بھی)", "Alle updates (ook als Claude begint)"),
    "Regular chats too (not only Code)": ("也包括普通聊天（不只是 Code）", "सामान्य चैट भी (सिर्फ़ Code नहीं)", "También los chats normales (no solo Code)", "Aussi les discussions normales (pas seulement Code)", "المحادثات العادية أيضًا (وليس Code فقط)", "সাধারণ চ্যাটও (শুধু Code নয়)", "Também os chats normais (não só Code)", "И обычные чаты (не только Code)", "عام چیٹس بھی (صرف Code نہیں)", "Ook gewone chats (niet alleen Code)"),
    "Christmas": ("圣诞节", "क्रिसमस", "Navidad", "Noël", "عيد الميلاد", "বড়দিন", "Natal", "Рождество", "کرسمس", "Kerst"),
    "Automatic (December to 6 January)": ("自动（12 月至 1 月 6 日）", "अपने आप (दिसंबर से 6 जनवरी तक)", "Automático (de diciembre al 6 de enero)", "Automatique (de décembre au 6 janvier)", "تلقائي (من ديسمبر حتى 6 يناير)", "স্বয়ংক্রিয় (ডিসেম্বর থেকে ৬ জানুয়ারি)", "Automático (de dezembro a 6 de janeiro)", "Автоматически (с декабря по 6 января)", "خودکار (دسمبر سے 6 جنوری تک)", "Automatisch (december tot 6 januari)"),
    "Always on": ("始终开启", "हमेशा चालू", "Siempre activado", "Toujours activé", "مفعّل دائمًا", "সবসময় চালু", "Sempre ativado", "Всегда включено", "ہمیشہ آن", "Altijd aan"),
    "Off": ("关闭", "बंद", "Desactivado", "Désactivé", "إيقاف", "বন্ধ", "Desativado", "Выключено", "بند", "Uit"),
    "Go away  (Ctrl+Alt+P)": ("走开  (Ctrl+Alt+P)", "चले जाओ  (Ctrl+Alt+P)", "Vete  (Ctrl+Alt+P)", "Va-t'en  (Ctrl+Alt+P)", "اذهب  (Ctrl+Alt+P)", "চলে যাও  (Ctrl+Alt+P)", "Vá embora  (Ctrl+Alt+P)", "Уходи  (Ctrl+Alt+P)", "چلے جاؤ  (Ctrl+Alt+P)", "Ga weg  (Ctrl+Alt+P)"),

    # ---------- Bitsy: tricks ----------
    "Sweep": ("扫地", "झाड़ू लगाओ", "Barrer", "Balayer", "اكنس", "ঝাড়ু দাও", "Varrer", "Подмести", "جھاڑو لگاؤ", "Vegen"),
    "Wave": ("挥手", "हाथ हिलाओ", "Saludar", "Faire coucou", "لوّح بيدك", "হাত নাড়ো", "Acenar", "Помахать", "ہاتھ ہلاؤ", "Zwaaien"),
    "Look around": ("四处看看", "चारों ओर देखो", "Mirar alrededor", "Regarder autour", "انظر حولك", "চারপাশে দেখো", "Olhar em volta", "Оглядеться", "ادھر ادھر دیکھو", "Rondkijken"),
    "Dance": ("跳舞", "नाचो", "Bailar", "Danser", "ارقص", "নাচো", "Dançar", "Танцевать", "ناچو", "Dansen"),
    "Stretch": ("伸懒腰", "अंगड़ाई लो", "Estirarse", "S'étirer", "تمطَّ", "আড়মোড়া ভাঙো", "Espreguiçar", "Потянуться", "انگڑائی لو", "Uitrekken"),
    "Jumping jacks": ("开合跳", "जंपिंग जैक", "Saltos de tijera", "Jumping jacks", "قفز الجاك", "জাম্পিং জ্যাক", "Polichinelos", "Прыжки «звёздочкой»", "جمپنگ جیکس", "Jumping jacks"),
    "Sneeze": ("打喷嚏", "छींको", "Estornudar", "Éternuer", "اعطس", "হাঁচি দাও", "Espirrar", "Чихнуть", "چھینکو", "Niezen"),
    "Catch snowflakes": ("接雪花", "बर्फ़ के फाहे पकड़ो", "Atrapar copos de nieve", "Attraper des flocons", "التقط ندف الثلج", "তুষারকণা ধরো", "Pegar flocos de neve", "Ловить снежинки", "برف کے گالے پکڑو", "Sneeuwvlokken vangen"),
    "Build a snowman": ("堆雪人", "हिममानव बनाओ", "Hacer un muñeco de nieve", "Faire un bonhomme de neige", "ابنِ رجل ثلج", "তুষারমানব বানাও", "Fazer um boneco de neve", "Слепить снеговика", "برفانی آدمی بناؤ", "Sneeuwpop bouwen"),

    # ---------- Bitsy: speech bubbles ----------
    "Claude is answering...": ("Claude 正在回答……", "Claude जवाब दे रहा है...", "Claude está respondiendo...", "Claude répond...", "Claude يجيب...", "Claude উত্তর দিচ্ছে...", "O Claude está respondendo...", "Claude отвечает...", "Claude جواب دے رہا ہے...", "Claude is aan het antwoorden..."),
    "Chat done": ("聊天完成", "चैट पूरी", "Chat listo", "Discussion terminée", "انتهت المحادثة", "চ্যাট শেষ", "Chat pronto", "Чат готов", "چیٹ مکمل", "Chat klaar"),
    "Claude has finished answering ({0} s).": ("Claude 已回答完毕（{0} 秒）。", "Claude ने जवाब दे दिया ({0} से.)।", "Claude ha terminado de responder ({0} s).", "Claude a fini de répondre ({0} s).", "انتهى Claude من الإجابة ({0} ث).", "Claude উত্তর দেওয়া শেষ করেছে ({0} সে.)।", "O Claude terminou de responder ({0} s).", "Claude закончил отвечать ({0} с).", "Claude نے جواب مکمل کر لیا ({0} سیکنڈ)۔", "Claude is klaar met antwoorden ({0} s)."),
    "Claude · {0}": ("Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}", "Claude · {0}"),
    "Done · {0}": ("完成 · {0}", "पूरा · {0}", "Listo · {0}", "Terminé · {0}", "تم · {0}", "শেষ · {0}", "Pronto · {0}", "Готово · {0}", "مکمل · {0}", "Klaar · {0}"),
    "Working · {0}": ("进行中 · {0}", "काम जारी · {0}", "Trabajando · {0}", "En cours · {0}", "قيد العمل · {0}", "কাজ চলছে · {0}", "Trabalhando · {0}", "В работе · {0}", "کام جاری · {0}", "Bezig · {0}"),
    "Claude needs you.": ("Claude 需要你。", "Claude को आपकी ज़रूरत है।", "Claude te necesita.", "Claude a besoin de toi.", "Claude يحتاجك.", "Claude-এর তোমাকে দরকার।", "O Claude precisa de você.", "Ты нужен Claude.", "Claude کو آپ کی ضرورت ہے۔", "Claude heeft je nodig."),
    "I'm done.": ("我完成了。", "मेरा काम हो गया।", "He terminado.", "J'ai fini.", "انتهيت.", "আমার কাজ শেষ।", "Terminei.", "Я закончил.", "میرا کام ہو گیا۔", "Ik ben klaar."),
    "On it.": ("马上开始。", "काम शुरू कर रहा हूँ।", "Manos a la obra.", "Je m'y mets.", "سأبدأ الآن.", "কাজ শুরু করছি।", "Mãos à obra.", "Берусь за дело.", "کام شروع کر رہا ہوں۔", "Ik ga aan de slag."),
    "On it: “{0}”": ("马上开始：“{0}”", "काम शुरू: “{0}”", "Manos a la obra: “{0}”", "Je m'y mets : « {0} »", "سأبدأ: «{0}»", "কাজ শুরু: “{0}”", "Mãos à obra: “{0}”", "Берусь: «{0}»", "کام شروع: “{0}”", "Ik ga aan de slag: “{0}”"),

    # ---------- Claude Pulse ----------
    "working": ("进行中", "काम जारी", "trabajando", "en cours", "قيد العمل", "কাজ চলছে", "trabalhando", "в работе", "کام جاری", "bezig"),
    "waiting for you": ("等你回应", "आपका इंतज़ार", "te espera", "t'attend", "بانتظارك", "তোমার অপেক্ষায়", "esperando você", "ждёт тебя", "آپ کا انتظار", "wacht op jou"),
    "done": ("完成", "पूरा", "listo", "terminé", "تم", "শেষ", "pronto", "готово", "مکمل", "klaar"),
    "error": ("出错", "त्रुटि", "error", "erreur", "خطأ", "ত্রুটি", "erro", "ошибка", "خرابی", "fout"),
    "idle": ("空闲", "निष्क्रिय", "inactivo", "inactif", "خامل", "নিষ্ক্রিয়", "inativo", "простаивает", "غیر فعال", "stil"),
    "Session without a folder": ("无文件夹的会话", "बिना फ़ोल्डर का सत्र", "Sesión sin carpeta", "Session sans dossier", "جلسة بلا مجلد", "ফোল্ডার ছাড়া সেশন", "Sessão sem pasta", "Сеанс без папки", "فولڈر کے بغیر سیشن", "Sessie zonder map"),
    "Writing an answer": ("正在写回答", "जवाब लिख रहा है", "Escribiendo una respuesta", "Rédige une réponse", "يكتب إجابة", "উত্তর লিখছে", "Escrevendo uma resposta", "Пишет ответ", "جواب لکھ رہا ہے", "Schrijft een antwoord"),
    "Thinking": ("思考中", "सोच रहा है", "Pensando", "Réfléchit", "يفكّر", "ভাবছে", "Pensando", "Думает", "سوچ رہا ہے", "Denkt na"),
    "Waiting for you": ("等你回应", "आपका इंतज़ार कर रहा है", "Te está esperando", "T'attend", "بانتظارك", "তোমার অপেক্ষায়", "Esperando você", "Ждёт тебя", "آپ کا انتظار کر رہا ہے", "Wacht op jou"),
    "Done": ("完成", "पूरा हुआ", "Listo", "Terminé", "تم", "শেষ", "Pronto", "Готово", "مکمل", "Klaar"),
    "Stopped with an error": ("因错误而停止", "त्रुटि के साथ रुका", "Detenido por un error", "Arrêté sur une erreur", "توقف بسبب خطأ", "ত্রুটির কারণে থেমেছে", "Parou com um erro", "Остановлен из-за ошибки", "خرابی کی وجہ سے رک گیا", "Gestopt met een fout"),
    "New session": ("新会话", "नया सत्र", "Nueva sesión", "Nouvelle session", "جلسة جديدة", "নতুন সেশন", "Nova sessão", "Новый сеанс", "نیا سیشن", "Nieuwe sessie"),
    "No news for a while": ("暂时没有新消息", "कुछ देर से कोई खबर नहीं", "Sin novedades desde hace rato", "Pas de nouvelles depuis un moment", "لا جديد منذ فترة", "কিছুক্ষণ ধরে কোনো খবর নেই", "Sem novidades há um tempo", "Давно нет новостей", "کچھ دیر سے کوئی خبر نہیں", "Geen nieuws meer"),
    "Editing {0}": ("正在编辑 {0}", "{0} संपादित कर रहा है", "Editando {0}", "Modifie {0}", "يحرّر {0}", "{0} সম্পাদনা করছে", "Editando {0}", "Редактирует {0}", "{0} میں ترمیم کر رہا ہے", "Bewerkt {0}"),
    "Editing a file": ("正在编辑文件", "फ़ाइल संपादित कर रहा है", "Editando un archivo", "Modifie un fichier", "يحرّر ملفًا", "একটি ফাইল সম্পাদনা করছে", "Editando um arquivo", "Редактирует файл", "فائل میں ترمیم کر رہا ہے", "Bewerkt een bestand"),
    "Reading {0}": ("正在读取 {0}", "{0} पढ़ रहा है", "Leyendo {0}", "Lit {0}", "يقرأ {0}", "{0} পড়ছে", "Lendo {0}", "Читает {0}", "{0} پڑھ رہا ہے", "Leest {0}"),
    "Reading a file": ("正在读取文件", "फ़ाइल पढ़ रहा है", "Leyendo un archivo", "Lit un fichier", "يقرأ ملفًا", "একটি ফাইল পড়ছে", "Lendo um arquivo", "Читает файл", "فائل پڑھ رہا ہے", "Leest een bestand"),
    "Running: {0}": ("正在运行：{0}", "चला रहा है: {0}", "Ejecutando: {0}", "Exécute : {0}", "يشغّل: {0}", "চালাচ্ছে: {0}", "Executando: {0}", "Выполняет: {0}", "چلا رہا ہے: {0}", "Voert uit: {0}"),
    "Searching files": ("正在搜索文件", "फ़ाइलें खोज रहा है", "Buscando en archivos", "Cherche dans les fichiers", "يبحث في الملفات", "ফাইল খুঁজছে", "Buscando nos arquivos", "Ищет в файлах", "فائلیں تلاش کر رہا ہے", "Zoekt in bestanden"),
    "Searching the web": ("正在搜索网络", "वेब पर खोज रहा है", "Buscando en la web", "Cherche sur le web", "يبحث في الويب", "ওয়েবে খুঁজছে", "Buscando na web", "Ищет в интернете", "ویب پر تلاش کر رہا ہے", "Zoekt op het web"),
    "Helpers at work": ("助手们正在工作", "सहायक काम पर हैं", "Ayudantes trabajando", "Des assistants au travail", "المساعدون يعملون", "সহকারীরা কাজ করছে", "Ajudantes trabalhando", "Помощники за работой", "مددگار کام کر رہے ہیں", "Helpers aan het werk"),
    "Using {0}": ("正在使用 {0}", "{0} का उपयोग कर रहा है", "Usando {0}", "Utilise {0}", "يستخدم {0}", "{0} ব্যবহার করছে", "Usando {0}", "Использует {0}", "{0} استعمال کر رہا ہے", "Gebruikt {0}"),
    "a connector": ("一个连接器", "एक कनेक्टर", "un conector", "un connecteur", "موصِّلًا", "একটি কানেক্টর", "um conector", "коннектор", "ایک کنیکٹر", "een koppeling"),
    "Size": ("大小", "आकार", "Tamaño", "Taille", "الحجم", "আকার", "Tamanho", "Размер", "سائز", "Grootte"),
    "Normal": ("正常", "सामान्य", "Normal", "Normale", "عادي", "স্বাভাবিক", "Normal", "Обычный", "عام", "Normaal"),
    "Large": ("大", "बड़ा", "Grande", "Grande", "كبير", "বড়", "Grande", "Большой", "بڑا", "Groot"),
    "Extra large": ("特大", "बहुत बड़ा", "Muy grande", "Très grande", "كبير جدًا", "খুব বড়", "Muito grande", "Очень большой", "بہت بڑا", "Extra groot"),
    "Screen {0}": ("屏幕 {0}", "स्क्रीन {0}", "Pantalla {0}", "Écran {0}", "الشاشة {0}", "স্ক্রিন {0}", "Tela {0}", "Экран {0}", "اسکرین {0}", "Scherm {0}"),
    " - primary": (" - 主屏幕", " - मुख्य", " - principal", " - principal", " - الرئيسية", " - প্রধান", " - principal", " - основной", " - مرکزی", " - hoofdscherm"),
    "Show regular chats too": ("也显示普通聊天", "सामान्य चैट भी दिखाएँ", "Mostrar también los chats normales", "Afficher aussi les discussions normales", "اعرض المحادثات العادية أيضًا", "সাধারণ চ্যাটও দেখাও", "Mostrar também os chats normais", "Показывать и обычные чаты", "عام چیٹس بھی دکھائیں", "Gewone chats ook tonen"),
    "Show usage limit": ("显示用量限制", "उपयोग सीमा दिखाएँ", "Mostrar el límite de uso", "Afficher la limite d'utilisation", "اعرض حد الاستخدام", "ব্যবহারের সীমা দেখাও", "Mostrar o limite de uso", "Показывать лимит", "استعمال کی حد دکھائیں", "Limiet tonen"),
    "Keep list open": ("保持列表打开", "सूची खुली रखें", "Mantener la lista abierta", "Garder la liste ouverte", "أبقِ القائمة مفتوحة", "তালিকা খোলা রাখো", "Manter a lista aberta", "Не закрывать список", "فہرست کھلی رکھیں", "Lijst altijd open"),
    "Clear finished sessions": ("清除已完成的会话", "पूरे हुए सत्र हटाएँ", "Borrar sesiones terminadas", "Effacer les sessions terminées", "امسح الجلسات المنتهية", "শেষ হওয়া সেশন মুছুন", "Limpar sessões concluídas", "Убрать завершённые сеансы", "مکمل سیشن ہٹائیں", "Klaar-sessies wissen"),
    "Clear all sessions": ("清除所有会话", "सभी सत्र हटाएँ", "Borrar todas las sesiones", "Effacer toutes les sessions", "امسح كل الجلسات", "সব সেশন মুছুন", "Limpar todas as sessões", "Убрать все сеансы", "تمام سیشن ہٹائیں", "Alle sessies wissen"),
    "Back to top centre": ("回到顶部中间", "ऊपर बीच में वापस", "Volver arriba al centro", "Revenir en haut au centre", "عُد إلى أعلى الوسط", "উপরে মাঝখানে ফিরে যাও", "Voltar ao topo, no centro", "Вернуть наверх по центру", "اوپر درمیان میں واپس", "Terug naar boven in het midden"),
    "limit {0}": ("限额 {0}", "सीमा {0}", "límite {0}", "limite {0}", "الحد {0}", "সীমা {0}", "limite {0}", "лимит {0}", "حد {0}", "limiet {0}"),
    "Limit: ": ("限额：", "सीमा: ", "Límite: ", "Limite : ", "الحد: ", "সীমা: ", "Limite: ", "Лимит: ", "حد: ", "Limiet: "),
    # ---------- v1.3 / v1.2 ----------
    "Celebrate": ("庆祝", "जश्न मनाओ", "Celebrar", "Faire la fête", "احتفل", "উদযাপন করো", "Comemorar", "Праздновать", "جشن مناؤ", "Feestje"),
    "Fireworks": ("放烟花", "आतिशबाज़ी", "Fuegos artificiales", "Feu d'artifice", "ألعاب نارية", "আতশবাজি", "Fogos de artifício", "Фейерверк", "آتش بازی", "Vuurwerk"),
    "New Year": ("新年", "नया साल", "Año Nuevo", "Nouvel An", "رأس السنة", "নববর্ষ", "Ano Novo", "Новый год", "نیا سال", "Oud & Nieuw"),
    "Automatic (31 December and 1 January)": ("自动（12 月 31 日和 1 月 1 日）", "अपने आप (31 दिसंबर और 1 जनवरी)", "Automático (31 de diciembre y 1 de enero)", "Automatique (31 décembre et 1er janvier)", "تلقائي (31 ديسمبر و1 يناير)", "স্বয়ংক্রিয় (৩১ ডিসেম্বর ও ১ জানুয়ারি)", "Automático (31 de dezembro e 1 de janeiro)", "Автоматически (31 декабря и 1 января)", "خودکار (31 دسمبر اور 1 جنوری)", "Automatisch (31 december en 1 januari)"),
    "Celebrate when Claude is done": ("Claude 完成时庆祝", "Claude का काम पूरा होने पर जश्न", "Celebrar cuando Claude termina", "Faire la fête quand Claude a fini", "احتفل عندما ينتهي Claude", "Claude শেষ করলে উদযাপন", "Comemorar quando o Claude terminar", "Праздновать, когда Claude закончил", "Claude کے ختم کرنے پر جشن", "Feestje als Claude klaar is"),
    "Sound when Claude needs you": ("Claude 需要你时发出声音", "Claude को आपकी ज़रूरत हो तो आवाज़", "Sonido cuando Claude te necesita", "Son quand Claude a besoin de toi", "صوت عندما يحتاجك Claude", "Claude-এর তোমাকে দরকার হলে শব্দ", "Som quando o Claude precisar de você", "Звук, когда ты нужен Claude", "Claude کو آپ کی ضرورت ہو تو آواز", "Geluid als Claude je nodig heeft"),
    "Show today's totals": ("显示今日统计", "आज का हिसाब दिखाएँ", "Mostrar el total de hoy", "Afficher le bilan du jour", "اعرض إجمالي اليوم", "আজকের হিসাব দেখাও", "Mostrar o total de hoje", "Показывать итоги дня", "آج کا حساب دکھائیں", "Totaal van vandaag tonen"),
    "Today: {0} done · {1} working": ("今天：完成 {0} 个 · 工作 {1}", "आज: {0} पूरे · {1} काम", "Hoy: {0} listas · {1} trabajando", "Aujourd'hui : {0} terminées · {1} de travail", "اليوم: {0} منجزة · {1} عمل", "আজ: {0}টি শেষ · {1} কাজ", "Hoje: {0} concluídas · {1} trabalhando", "Сегодня: готово {0} · в работе {1}", "آج: {0} مکمل · {1} کام", "Vandaag: {0} klaar · {1} bezig"),
    # ---------- v1.4: snip to Claude ----------
    "Snip to Claude  (Ctrl+Alt+S)": ("截图发给 Claude  (Ctrl+Alt+S)", "Claude को स्क्रीन का टुकड़ा भेजो  (Ctrl+Alt+S)", "Recorte para Claude  (Ctrl+Alt+S)", "Capture pour Claude  (Ctrl+Alt+S)", "قصاصة إلى Claude  (Ctrl+Alt+S)", "Claude-কে স্ক্রিনের অংশ পাঠাও  (Ctrl+Alt+S)", "Recorte para o Claude  (Ctrl+Alt+S)", "Фрагмент экрана для Claude  (Ctrl+Alt+S)", "Claude کو اسکرین کا ٹکڑا بھیجو  (Ctrl+Alt+S)", "Knip naar Claude  (Ctrl+Alt+S)"),
    "Snip settings": ("截图设置", "स्निप सेटिंग्स", "Ajustes de recorte", "Réglages de capture", "إعدادات القصاصة", "স্নিপ সেটিংস", "Configurações de recorte", "Настройки фрагмента", "اسنیپ کی ترتیبات", "Knip-instellingen"),
    "Paste straight into the Claude app": ("直接粘贴到 Claude 应用", "सीधे Claude ऐप में चिपकाओ", "Pegar directamente en la app de Claude", "Coller directement dans l'app Claude", "الصق مباشرة في تطبيق Claude", "সরাসরি Claude অ্যাপে পেস্ট করো", "Colar direto no app do Claude", "Сразу вставлять в приложение Claude", "سیدھا Claude ایپ میں چسپاں کرو", "Meteen in de Claude-app plakken"),
    "Keep a copy in Pictures\\Bitsy snips": ("在 图片\\Bitsy snips 保存副本", "Pictures\\Bitsy snips में कॉपी रखो", "Guardar una copia en Imágenes\\Bitsy snips", "Garder une copie dans Images\\Bitsy snips", "احتفظ بنسخة في الصور\\Bitsy snips", "Pictures\\Bitsy snips-এ একটি কপি রাখো", "Guardar uma cópia em Imagens\\Bitsy snips", "Сохранять копию в Изображения\\Bitsy snips", "Pictures\\Bitsy snips میں کاپی رکھو", "Kopie bewaren in Afbeeldingen\\Bitsy snips"),
    "Open snips folder": ("打开截图文件夹", "स्निप फ़ोल्डर खोलो", "Abrir carpeta de recortes", "Ouvrir le dossier des captures", "افتح مجلد القصاصات", "স্নিপ ফোল্ডার খোলো", "Abrir pasta de recortes", "Открыть папку фрагментов", "اسنیپ فولڈر کھولو", "Map met knipsels openen"),
    "Drag to snip  ·  click = whole screen  ·  Esc = cancel": ("拖动截图  ·  单击 = 整个屏幕  ·  Esc = 取消", "खींचकर चुनो  ·  क्लिक = पूरी स्क्रीन  ·  Esc = रद्द", "Arrastra para recortar  ·  clic = pantalla entera  ·  Esc = cancelar", "Glisse pour capturer  ·  clic = écran entier  ·  Échap = annuler", "اسحب للقص  ·  نقرة = الشاشة كلها  ·  Esc = إلغاء", "টেনে নির্বাচন করো  ·  ক্লিক = পুরো স্ক্রিন  ·  Esc = বাতিল", "Arraste para recortar  ·  clique = tela inteira  ·  Esc = cancelar", "Выдели мышью  ·  щелчок = весь экран  ·  Esc = отмена", "کھینچ کر منتخب کرو  ·  کلک = پوری اسکرین  ·  Esc = منسوخ", "Sleep om te knippen  ·  klik = heel scherm  ·  Esc = stoppen"),
    "Snip": ("截图", "स्निप", "Recorte", "Capture", "قصاصة", "স্নিপ", "Recorte", "Фрагмент", "اسنیپ", "Knipsel"),
    "Pasted into Claude. Type your question and send it.": ("已粘贴到 Claude。输入你的问题并发送。", "Claude में चिपका दिया। अपना सवाल लिखो और भेजो।", "Pegado en Claude. Escribe tu pregunta y envíala.", "Collé dans Claude. Écris ta question et envoie-la.", "تم اللصق في Claude. اكتب سؤالك وأرسله.", "Claude-এ পেস্ট হয়েছে। প্রশ্ন লিখে পাঠাও।", "Colado no Claude. Escreva sua pergunta e envie.", "Вставлено в Claude. Напиши вопрос и отправь.", "Claude میں چسپاں ہو گیا۔ اپنا سوال لکھو اور بھیجو۔", "In Claude geplakt. Typ je vraag en verstuur."),
    "Copied. Press Ctrl+V in Claude (in a terminal: Alt+V).": ("已复制。在 Claude 中按 Ctrl+V（终端中：Alt+V）。", "कॉपी हो गया। Claude में Ctrl+V दबाओ (टर्मिनल में: Alt+V)।", "Copiado. Pulsa Ctrl+V en Claude (en una terminal: Alt+V).", "Copié. Appuie sur Ctrl+V dans Claude (dans un terminal : Alt+V).", "تم النسخ. اضغط Ctrl+V في Claude (في الطرفية: Alt+V).", "কপি হয়েছে। Claude-এ Ctrl+V চাপো (টার্মিনালে: Alt+V)।", "Copiado. Pressione Ctrl+V no Claude (no terminal: Alt+V).", "Скопировано. Нажми Ctrl+V в Claude (в терминале: Alt+V).", "کاپی ہو گیا۔ Claude میں Ctrl+V دبائیں (ٹرمینل میں: Alt+V)۔", "Gekopieerd. Druk Ctrl+V in Claude (in een terminal: Alt+V)."),
    # ---------- v1.5 ----------
    "Your question for Claude": ("你想问 Claude 的问题", "Claude से आपका सवाल", "Tu pregunta para Claude", "Ta question pour Claude", "سؤالك إلى Claude", "Claude-এর জন্য তোমার প্রশ্ন", "Sua pergunta para o Claude", "Твой вопрос для Claude", "Claude کے لیے آپ کا سوال", "Je vraag voor Claude"),
    "Enter = send  ·  Esc = picture only": ("Enter = 发送  ·  Esc = 只发图片", "Enter = भेजो  ·  Esc = सिर्फ़ तस्वीर", "Enter = enviar  ·  Esc = solo la imagen", "Entrée = envoyer  ·  Échap = image seule", "Enter = إرسال  ·  Esc = الصورة فقط", "Enter = পাঠাও  ·  Esc = শুধু ছবি", "Enter = enviar  ·  Esc = só a imagem", "Enter = отправить  ·  Esc = только картинка", "Enter = بھیجو  ·  Esc = صرف تصویر", "Enter = versturen  ·  Esc = alleen de afbeelding"),
    "Ask a question after snipping": ("截图后输入问题", "स्निप के बाद सवाल पूछो", "Preguntar algo después del recorte", "Poser une question après la capture", "اطرح سؤالاً بعد القص", "স্নিপের পরে প্রশ্ন করো", "Fazer uma pergunta depois do recorte", "Спрашивать вопрос после фрагмента", "اسنیپ کے بعد سوال پوچھو", "Na het knippen een vraag stellen"),
    "Send it right away": ("立即发送", "तुरंत भेजो", "Enviar enseguida", "Envoyer tout de suite", "أرسل فوراً", "সঙ্গে সঙ্গে পাঠাও", "Enviar na hora", "Отправлять сразу", "فوراً بھیجو", "Meteen versturen"),
    "Sent to Claude.": ("已发送给 Claude。", "Claude को भेज दिया।", "Enviado a Claude.", "Envoyé à Claude.", "أُرسل إلى Claude.", "Claude-কে পাঠানো হয়েছে।", "Enviado ao Claude.", "Отправлено Claude.", "Claude کو بھیج دیا۔", "Naar Claude gestuurd."),
    "Usage limit": ("用量上限", "उपयोग सीमा", "Límite de uso", "Limite d'utilisation", "حد الاستخدام", "ব্যবহারের সীমা", "Limite de uso", "Лимит использования", "استعمال کی حد", "Gebruikslimiet"),
    "You've used {0}% of your limit. It resets at {1}.": ("你已用掉上限的 {0}%。将于 {1} 重置。", "आपने अपनी सीमा का {0}% इस्तेमाल कर लिया है। यह {1} पर रीसेट होगी।", "Has usado el {0}% de tu límite. Se reinicia a las {1}.", "Tu as utilisé {0} % de ta limite. Elle se réinitialise à {1}.", "استخدمت {0}% من حدّك. يُعاد ضبطه عند {1}.", "তুমি সীমার {0}% ব্যবহার করেছ। {1}-এ আবার শুরু হবে।", "Você usou {0}% do seu limite. Ele reinicia às {1}.", "Ты использовал {0}% лимита. Он обновится в {1}.", "آپ نے اپنی حد کا {0}% استعمال کر لیا ہے۔ یہ {1} پر ری سیٹ ہوگی۔", "Je hebt {0}% van je limiet gebruikt. Die wordt om {1} weer vrijgegeven."),
    "You've used {0}% of your limit.": ("你已用掉上限的 {0}%。", "आपने अपनी सीमा का {0}% इस्तेमाल कर लिया है।", "Has usado el {0}% de tu límite.", "Tu as utilisé {0} % de ta limite.", "استخدمت {0}% من حدّك.", "তুমি সীমার {0}% ব্যবহার করেছ।", "Você usou {0}% do seu limite.", "Ты использовал {0}% лимита.", "آپ نے اپنی حد کا {0}% استعمال کر لیا ہے۔", "Je hebt {0}% van je limiet gebruikt."),
    "Warn me near my usage limit": ("接近用量上限时提醒我", "सीमा के पास पहुँचने पर चेतावनी दो", "Avisarme cerca del límite de uso", "M'avertir près de ma limite", "نبّهني قرب حد الاستخدام", "সীমার কাছে পৌঁছালে সতর্ক করো", "Me avisar perto do limite de uso", "Предупреждать у лимита", "حد کے قریب ہونے پر خبردار کرو", "Waarschuw me als mijn limiet bijna op is"),
    "Summary when I come back": ("回来时给我总结", "लौटने पर सारांश दो", "Resumen cuando vuelva", "Résumé à mon retour", "ملخص عند عودتي", "ফিরে এলে সারাংশ দাও", "Resumo quando eu voltar", "Сводка, когда я вернусь", "واپسی پر خلاصہ دو", "Samenvatting als ik terugkom"),
    "While you were away": ("你离开期间", "जब आप दूर थे", "Mientras no estabas", "Pendant ton absence", "أثناء غيابك", "তুমি যখন ছিলে না", "Enquanto você estava fora", "Пока тебя не было", "جب آپ دور تھے", "Terwijl je weg was"),
    "Claude finished {0} task(s): {1}.": ("Claude 完成了 {0} 个任务：{1}。", "Claude ने {0} काम पूरे किए: {1}।", "Claude terminó {0} tarea(s): {1}.", "Claude a terminé {0} tâche(s) : {1}.", "أنهى Claude {0} مهمة: {1}.", "Claude {0}টি কাজ শেষ করেছে: {1}।", "O Claude terminou {0} tarefa(s): {1}.", "Claude завершил задач: {0} ({1}).", "Claude نے {0} کام مکمل کیے: {1}۔", "Claude heeft {0} taak/taken afgerond: {1}."),
    "Waiting for you: {0}.": ("等你处理：{0}。", "आपका इंतज़ार: {0}।", "Esperándote: {0}.", "En attente de toi : {0}.", "بانتظارك: {0}.", "তোমার অপেক্ষায়: {0}।", "Esperando você: {0}.", "Ждут тебя: {0}.", "آپ کا انتظار: {0}۔", "Wacht op jou: {0}."),
    "Could not take the snip.":("无法截图。", "स्निप नहीं ले सका।", "No se pudo hacer el recorte.", "Impossible de faire la capture.", "تعذّر أخذ القصاصة.", "স্নিপ নেওয়া গেল না।", "Não foi possível fazer o recorte.", "Не удалось сделать фрагмент.", "اسنیپ نہیں لیا جا سکا۔", "Knippen is niet gelukt."),
}

_ORDER = ["zh", "hi", "es", "fr", "ar", "bn", "pt", "ru", "ur", "nl"]
RTL = {"ar", "ur"}


def tr(text, lang="en", *args):
    """Translate an English text; fills {0}, {1}, ... with args."""
    if lang != "en" and text in _T:
        row = _T[text]
        out = row[_ORDER.index(lang)] if lang in _ORDER else text
    else:
        out = text
    return out.format(*args) if args else out
