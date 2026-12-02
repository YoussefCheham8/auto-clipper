(function () {
  "use strict";

  const $ = (id) => document.getElementById(String(id).replace(/^#/, ""));
  const THEMES = ["aurora", "midnight", "sunset", "forest", "daylight"];
  const LANGUAGES = ["en", "ar", "fr", "ru"];
  const THEME_KEYS = {
    aurora: "themeAurora",
    midnight: "themeMidnight",
    sunset: "themeSunset",
    forest: "themeForest",
    daylight: "themeDaylight",
  };
  const LANGUAGE_NAMES = { en: "English", ar: "العربية", fr: "Français", ru: "Русский" };
  const REASON_KEYS = {
    "Top moment": "reasonTop",
    "Audio peak": "reasonAudio",
    "Fast action": "reasonMotion",
    "Scene change": "reasonScene",
    "Steady highlight": "reasonSteady",
  };
  const QUEUE_STATUS_KEYS = {
    pending: "queueStatusPending",
    downloading: "queueStatusDownloading",
    analyzing: "queueStatusAnalyzing",
    exporting: "queueStatusExporting",
    done: "queueStatusDone",
    error: "queueStatusError",
    cancelled: "queueStatusCancelled",
  };
  const QUEUE_EMOJI = {
    pending: "⏳",
    downloading: "⬇️",
    analyzing: "🔍",
    exporting: "🎬",
    done: "✅",
    error: "❌",
    cancelled: "⏹️",
  };

  const I18N = {
    en: {
      brandTagline: "Find the moments worth sharing",
      healthChecking: "Checking FFmpeg…",
      healthReady: "FFmpeg ready",
      healthMissing: "FFmpeg missing",
      healthYtdlpChecking: "yt-dlp…",
      healthYtdlpReady: "yt-dlp ready",
      healthYtdlpMissing: "yt-dlp missing",
      settingsTitle: "Settings",
      eyebrow: "AUTOMATIC HIGHLIGHT DETECTION",
      introTitle: "Drop a video. Get your best clips.",
      introDesc: "Auto-Clipper scans audio energy and on-screen action, picks the most exciting moments, and exports ready-to-share clips.",
      statClips: "clips found",
      statTime: "source length",
      dropTitle: "Drag & drop your video here",
      dropDesc: "or pick a video file from your computer",
      linkTitle: "Paste a YouTube or Kick link",
      urlPlaceholder: "Paste a YouTube or Kick link…",
      urlBtn: "Load link",
      urlHint: "YouTube & Kick · free, no account needed",
      orPick: "or pick a file",
      browseBtn: "Choose video",
      formats: "MP4 · MKV · MOV · WEBM · AVI · more",
      change: "Change",
      clear: "Clear",
      clipSettings: "Clip settings",
      clipSettingsSub: "Fine-tune what counts as a highlight",
      clipLength: "Clip length",
      secondsPerClip: "Seconds per clip",
      clipCount: "Number of clips",
      maxClips: "Maximum clips to create",
      sensitivity: "Sensitivity",
      calm: "Calm",
      actionPacked: "Action-packed",
      preciseCuts: "Precise cuts",
      preciseDesc: "Re-encode for frame-accurate trim",
      preciseHint: "Turn off for a much faster stream copy",
      outputFolder: "Output folder",
      outputPlaceholder: "Next to your video",
      browse: "Browse…",
      downloadSettings: "Downloads",
      downloadSettingsSub: "Link downloads, quality and cookies",
      quality: "Max quality",
      quality720: "720p — fastest",
      quality1080: "1080p — balanced",
      qualityBest: "Best available",
      qualityHint: "Higher quality means bigger files and slower downloads",
      cookies: "Cookies file (optional)",
      cookiesPlaceholder: "No cookies file",
      choose: "Choose…",
      cookiesHint: "Needed for private or age-restricted videos",
      cache: "Download cache",
      clearDownloads: "Clear downloaded videos",
      cacheHint: "Cached videos make re-runs instant",
      appearance: "Appearance",
      appearanceSub: "Pick a theme and a language",
      theme: "Theme",
      themeHint: "Your current Aurora look is still here — try the others 🌈",
      themeAurora: "Aurora",
      themeMidnight: "Midnight",
      themeSunset: "Sunset",
      themeForest: "Forest",
      themeDaylight: "Daylight",
      language: "Language",
      languageHint: "Arabic switches the layout to right-to-left",
      findBtn: "Find best moments",
      openFolder: "Open output folder",
      progressWorking: "Working…",
      progressDownloading: "Downloading video…",
      progressAnalyzing: "Finding your best moments…",
      progressExporting: "Exporting clips…",
      cancel: "Cancel",
      resultsEyebrow: "RESULTS",
      resultsTitle: "Your highlight moments",
      exportAll: "Export all clips",
      playClip: "Play clip",
      footerLocal: "Auto-Clipper · local processing, links downloaded only when you ask",
      footerReady: "Ready",
      toastTheme: "Theme: {name} 🎨",
      toastLanguage: "Language: {name} 🌍",
      toastOutput: "Output folder updated",
      toastCleared: "Cleared",
      toastLoaded: "Video loaded",
      toastDownloading: "Downloading video…",
      toastExporting: "Exporting clips…",
      toastCancelling: "Cancelling…",
      toastFfmpegMissing: "FFmpeg is missing. Install it or set the path in Settings.",
      toastYtdlpMissing: "yt-dlp is not installed. Run: py -m pip install yt-dlp",
      toastCookies: "Cookies file set",
      toastDownloadsCleared: "Download cache cleared",
      genericError: "Something went wrong.",
      noAudio: "no audio",
      clipWord: "clip",
      startsAt: "starts at",
      unitSeconds: "s",
      reasonTop: "Top moment",
      reasonAudio: "Audio peak",
      reasonMotion: "Fast action",
      reasonScene: "Scene change",
      reasonSteady: "Steady highlight",
      originYouTube: "YouTube",
      originKick: "Kick",
      originFile: "Local file",
      err_window: "Window is not ready.",
      err_missing_file: "That file does not exist.",
      err_unsupported_file: "Unsupported file type. Choose a video or audio file.",
      err_ffmpeg_missing: "FFmpeg is missing. Install it or set the path in Settings.",
      err_media: "This file has no readable media stream.",
      err_busy: "A task is already running.",
      err_no_source: "Choose a video or link first.",
      err_no_moments: "Find highlight moments first.",
      err_no_output: "No output folder selected.",
      err_output_failed: "Could not open that folder or clip.",
      err_not_exported: "Export this clip before playing it.",
      err_missing_ytdlp: "yt-dlp is not installed. Run: py -m pip install yt-dlp",
      err_bad_url: "That does not look like a valid link.",
      err_unsupported: "Only YouTube and Kick links are supported.",
      err_live: "Live streams are not supported. Use a finished video or clip.",
      err_private: "This video is private, age-restricted or members-only. Add a cookies.txt file.",
      err_geo: "This video is not available in your region.",
      err_download_failed: "The download failed. Try updating yt-dlp.",
      err_export_failed: "Export failed.",
    },
    ar: {
      brandTagline: "اعثر على اللحظات التي تستحق المشاركة",
      healthChecking: "جارٍ فحص FFmpeg…",
      healthReady: "FFmpeg جاهز",
      healthMissing: "FFmpeg غير موجود",
      healthYtdlpChecking: "yt-dlp…",
      healthYtdlpReady: "yt-dlp جاهز",
      healthYtdlpMissing: "yt-dlp غير موجود",
      settingsTitle: "الإعدادات",
      eyebrow: "اكتشاف اللحظات المميزة تلقائيًا",
      introTitle: "أسقط فيديو واحصل على أفضل المقاطع.",
      introDesc: "يفحص Auto-Clipper طاقة الصوت والحركة على الشاشة، ويختار أكثر اللحظات إثارة، ويصدّر مقاطع جاهزة للمشاركة.",
      statClips: "مقاطع موجودة",
      statTime: "مدة المصدر",
      dropTitle: "اسحب وأفلت الفيديو هنا",
      dropDesc: "أو اختر ملف فيديو من جهازك",
      linkTitle: "ألصق رابط يوتيوب أو كيك",
      urlPlaceholder: "ألصق رابط يوتيوب أو كيك…",
      urlBtn: "تحميل الرابط",
      urlHint: "يوتيوب وكيك · مجانًا، دون حساب",
      orPick: "أو اختر ملفًا",
      browseBtn: "اختر فيديو",
      formats: "MP4 · MKV · MOV · WEBM · AVI · المزيد",
      change: "تغيير",
      clear: "مسح",
      clipSettings: "إعدادات المقاطع",
      clipSettingsSub: "اضبط ما يُعتبر لحظة مميزة",
      clipLength: "طول المقطع",
      secondsPerClip: "ثوانٍ لكل مقطع",
      clipCount: "عدد المقاطع",
      maxClips: "الحد الأقصى للمقاطع",
      sensitivity: "الحساسية",
      calm: "هادئ",
      actionPacked: "حركة كثيرة",
      preciseCuts: "قص دقيق",
      preciseDesc: "إعادة ترميز لقص دقيق بالإطار",
      preciseHint: "أوقفه لنسخ أسرع بكثير",
      outputFolder: "مجلد الإخراج",
      outputPlaceholder: "بجوار الفيديو",
      browse: "استعراض…",
      downloadSettings: "التنزيلات",
      downloadSettingsSub: "الجودة وملفات تعريف الارتباط",
      quality: "أقصى جودة",
      quality720: "720p — الأسرع",
      quality1080: "1080p — متوازن",
      qualityBest: "الأفضل المتاح",
      qualityHint: "الجودة الأعلى تعني ملفات أكبر وتنزيلًا أبطأ",
      cookies: "ملف تعريف الارتباط (اختياري)",
      cookiesPlaceholder: "لا يوجد ملف",
      choose: "اختيار…",
      cookiesHint: "مطلوب للفيديوهات الخاصة أو المقيدة بالعمر",
      cache: "ذاكرة التنزيل",
      clearDownloads: "مسح الفيديوهات المنزلة",
      cacheHint: "الفيديوهات المخزنة تجعل الإعادة فورية",
      appearance: "المظهر",
      appearanceSub: "اختر سمة ولغة",
      theme: "السمة",
      themeHint: "مظهر Aurora الحالي ما زال هنا — جرّب البقية 🌈",
      themeAurora: "الشفق القطبي",
      themeMidnight: "منتصف الليل",
      themeSunset: "الغروب",
      themeForest: "الغابة",
      themeDaylight: "النهار",
      language: "اللغة",
      languageHint: "العربية تحوّل التخطيط من اليمين إلى اليسار",
      findBtn: "ابحث عن أفضل اللحظات",
      openFolder: "فتح مجلد الإخراج",
      progressWorking: "جارٍ العمل…",
      progressDownloading: "جارٍ تنزيل الفيديو…",
      progressAnalyzing: "جارٍ إيجاد أفضل اللحظات…",
      progressExporting: "جارٍ تصدير المقاطع…",
      cancel: "إلغاء",
      resultsEyebrow: "النتائج",
      resultsTitle: "لحظاتك المميزة",
      exportAll: "تصدير كل المقاطع",
      playClip: "تشغيل المقطع",
      footerLocal: "Auto-Clipper · معالجة محلية، والروابط تُنزّل عند طلبك فقط",
      footerReady: "جاهز",
      toastTheme: "السمة: {name} 🎨",
      toastLanguage: "اللغة: {name} 🌍",
      toastOutput: "تم تحديث مجلد الإخراج",
      toastCleared: "تم المسح",
      toastLoaded: "تم تحميل الفيديو",
      toastDownloading: "جارٍ تنزيل الفيديو…",
      toastExporting: "جارٍ تصدير المقاطع…",
      toastCancelling: "جارٍ الإلغاء…",
      toastFfmpegMissing: "FFmpeg غير موجود. ثبّته أو حدد مساره في الإعدادات.",
      toastYtdlpMissing: "yt-dlp غير مثبت. شغّل: py -m pip install yt-dlp",
      toastCookies: "تم تعيين ملف تعريف الارتباط",
      toastDownloadsCleared: "تم مسح ذاكرة التنزيل",
      genericError: "حدث خطأ ما.",
      noAudio: "بدون صوت",
      clipWord: "مقطع",
      startsAt: "يبدأ عند",
      unitSeconds: "ث",
      reasonTop: "أفضل لحظة",
      reasonAudio: "ذروة صوتية",
      reasonMotion: "حركة سريعة",
      reasonScene: "تغيّر مشهد",
      reasonSteady: "لحظة ثابتة",
      originYouTube: "يوتيوب",
      originKick: "كيك",
      originFile: "ملف محلي",
      err_window: "النافذة غير جاهزة.",
      err_missing_file: "هذا الملف غير موجود.",
      err_unsupported_file: "نوع الملف غير مدعوم. اختر فيديو أو ملف صوت.",
      err_ffmpeg_missing: "FFmpeg غير موجود. ثبّته أو حدد مساره في الإعدادات.",
      err_media: "لا يحتوي هذا الملف على مسار وسائط قابل للقراءة.",
      err_busy: "هناك مهمة قيد التشغيل بالفعل.",
      err_no_source: "اختر فيديو أو رابطًا أولًا.",
      err_no_moments: "ابحث عن اللحظات المميزة أولًا.",
      err_no_output: "لم يتم اختيار مجلد إخراج.",
      err_output_failed: "تعذّر فتح المجلد أو المقطع.",
      err_not_exported: "صدّر هذا المقطع قبل تشغيله.",
      err_missing_ytdlp: "yt-dlp غير مثبت. شغّل: py -m pip install yt-dlp",
      err_bad_url: "هذا لا يبدو رابطًا صالحًا.",
      err_unsupported: "روابط يوتيوب وكيك فقط مدعومة.",
      err_live: "البث المباشر غير مدعوم. استخدم فيديو منتهيًا أو مقطعًا.",
      err_private: "هذا الفيديو خاص أو مقيد بالعمر أو للأعضاء فقط. أضف ملف cookies.txt.",
      err_geo: "هذا الفيديو غير متاح في منطقتك.",
      err_download_failed: "فشل التنزيل. جرّب تحديث yt-dlp.",
      err_export_failed: "فشل التصدير.",
    },
    fr: {
      brandTagline: "Trouvez les moments qui méritent d'être partagés",
      healthChecking: "Vérification de FFmpeg…",
      healthReady: "FFmpeg prêt",
      healthMissing: "FFmpeg manquant",
      healthYtdlpChecking: "yt-dlp…",
      healthYtdlpReady: "yt-dlp prêt",
      healthYtdlpMissing: "yt-dlp manquant",
      settingsTitle: "Paramètres",
      eyebrow: "DÉTECTION AUTOMATIQUE DES TEMPS FORTS",
      introTitle: "Déposez une vidéo. Obtenez vos meilleurs extraits.",
      introDesc: "Auto-Clipper analyse l'énergie audio et l'action à l'écran, sélectionne les moments les plus forts et exporte des extraits prêts à partager.",
      statClips: "extraits trouvés",
      statTime: "durée de la source",
      dropTitle: "Glissez-déposez votre vidéo ici",
      dropDesc: "ou choisissez un fichier vidéo sur votre ordinateur",
      linkTitle: "Collez un lien YouTube ou Kick",
      urlPlaceholder: "Collez un lien YouTube ou Kick…",
      urlBtn: "Charger le lien",
      urlHint: "YouTube et Kick · gratuit, sans compte",
      orPick: "ou choisissez un fichier",
      browseBtn: "Choisir une vidéo",
      formats: "MP4 · MKV · MOV · WEBM · AVI · plus",
      change: "Changer",
      clear: "Effacer",
      clipSettings: "Réglages des extraits",
      clipSettingsSub: "Ajustez ce qui compte comme un temps fort",
      clipLength: "Durée de l'extrait",
      secondsPerClip: "Secondes par extrait",
      clipCount: "Nombre d'extraits",
      maxClips: "Nombre maximum d'extraits",
      sensitivity: "Sensibilité",
      calm: "Calme",
      actionPacked: "Plein d'action",
      preciseCuts: "Coupes précises",
      preciseDesc: "Réencoder pour une coupe image par image",
      preciseHint: "Désactivez pour une copie beaucoup plus rapide",
      outputFolder: "Dossier de sortie",
      outputPlaceholder: "À côté de votre vidéo",
      browse: "Parcourir…",
      downloadSettings: "Téléchargements",
      downloadSettingsSub: "Qualité des liens et cookies",
      quality: "Qualité maximale",
      quality720: "720p — le plus rapide",
      quality1080: "1080p — équilibré",
      qualityBest: "Meilleure disponible",
      qualityHint: "Une qualité supérieure signifie des fichiers plus gros et des téléchargements plus lents",
      cookies: "Fichier de cookies (facultatif)",
      cookiesPlaceholder: "Aucun fichier de cookies",
      choose: "Choisir…",
      cookiesHint: "Nécessaire pour les vidéos privées ou réservées aux adultes",
      cache: "Cache de téléchargement",
      clearDownloads: "Supprimer les vidéos téléchargées",
      cacheHint: "Les vidéos en cache rendent les relances instantanées",
      appearance: "Apparence",
      appearanceSub: "Choisissez un thème et une langue",
      theme: "Thème",
      themeHint: "Votre thème Aurora actuel est toujours là — essayez les autres 🌈",
      themeAurora: "Aurore",
      themeMidnight: "Minuit",
      themeSunset: "Coucher de soleil",
      themeForest: "Forêt",
      themeDaylight: "Jour",
      language: "Langue",
      languageHint: "L'arabe passe la mise en page de droite à gauche",
      findBtn: "Trouver les meilleurs moments",
      openFolder: "Ouvrir le dossier de sortie",
      progressWorking: "En cours…",
      progressDownloading: "Téléchargement de la vidéo…",
      progressAnalyzing: "Recherche des meilleurs moments…",
      progressExporting: "Exportation des extraits…",
      cancel: "Annuler",
      resultsEyebrow: "RÉSULTATS",
      resultsTitle: "Vos moments forts",
      exportAll: "Exporter tous les extraits",
      playClip: "Lire l'extrait",
      footerLocal: "Auto-Clipper · traitement local, liens téléchargés uniquement sur demande",
      footerReady: "Prêt",
      toastTheme: "Thème : {name} 🎨",
      toastLanguage: "Langue : {name} 🌍",
      toastOutput: "Dossier de sortie mis à jour",
      toastCleared: "Effacé",
      toastLoaded: "Vidéo chargée",
      toastDownloading: "Téléchargement de la vidéo…",
      toastExporting: "Exportation des extraits…",
      toastCancelling: "Annulation…",
      toastFfmpegMissing: "FFmpeg est manquant. Installez-le ou définissez son chemin dans les paramètres.",
      toastYtdlpMissing: "yt-dlp n'est pas installé. Exécutez : py -m pip install yt-dlp",
      toastCookies: "Fichier de cookies défini",
      toastDownloadsCleared: "Cache de téléchargement supprimé",
      genericError: "Une erreur est survenue.",
      noAudio: "sans audio",
      clipWord: "extrait",
      startsAt: "commence à",
      unitSeconds: "s",
      reasonTop: "Meilleur moment",
      reasonAudio: "Pic audio",
      reasonMotion: "Action rapide",
      reasonScene: "Changement de scène",
      reasonSteady: "Moment stable",
      originYouTube: "YouTube",
      originKick: "Kick",
      originFile: "Fichier local",
      err_window: "La fenêtre n'est pas prête.",
      err_missing_file: "Ce fichier n'existe pas.",
      err_unsupported_file: "Type de fichier non pris en charge. Choisissez une vidéo ou un fichier audio.",
      err_ffmpeg_missing: "FFmpeg est manquant. Installez-le ou définissez son chemin dans les paramètres.",
      err_media: "Ce fichier ne contient aucun flux multimédia lisible.",
      err_busy: "Une tâche est déjà en cours.",
      err_no_source: "Choisissez d'abord une vidéo ou un lien.",
      err_no_moments: "Trouvez d'abord les moments forts.",
      err_no_output: "Aucun dossier de sortie sélectionné.",
      err_output_failed: "Impossible d'ouvrir ce dossier ou cet extrait.",
      err_not_exported: "Exportez cet extrait avant de le lire.",
      err_missing_ytdlp: "yt-dlp n'est pas installé. Exécutez : py -m pip install yt-dlp",
      err_bad_url: "Ce lien ne semble pas valide.",
      err_unsupported: "Seuls les liens YouTube et Kick sont pris en charge.",
      err_live: "Les directs ne sont pas pris en charge. Utilisez une vidéo terminée ou un clip.",
      err_private: "Cette vidéo est privée, réservée aux adultes ou aux membres. Ajoutez un fichier cookies.txt.",
      err_geo: "Cette vidéo n'est pas disponible dans votre région.",
      err_download_failed: "Le téléchargement a échoué. Essayez de mettre à jour yt-dlp.",
      err_export_failed: "L'exportation a échoué.",
    },
    ru: {
      brandTagline: "Находите моменты, которыми стоит поделиться",
      healthChecking: "Проверка FFmpeg…",
      healthReady: "FFmpeg готов",
      healthMissing: "FFmpeg не найден",
      healthYtdlpChecking: "yt-dlp…",
      healthYtdlpReady: "yt-dlp готов",
      healthYtdlpMissing: "yt-dlp не найден",
      settingsTitle: "Настройки",
      eyebrow: "АВТОМАТИЧЕСКИЙ ПОИСК ЯРКИХ МОМЕНТОВ",
      introTitle: "Загрузите видео. Получите лучшие клипы.",
      introDesc: "Auto-Clipper анализирует громкость звука и движение в кадре, выбирает самые яркие моменты и экспортирует готовые к публикации клипы.",
      statClips: "клипов найдено",
      statTime: "длительность источника",
      dropTitle: "Перетащите видео сюда",
      dropDesc: "или выберите видеофайл на компьютере",
      linkTitle: "Вставьте ссылку YouTube или Kick",
      urlPlaceholder: "Вставьте ссылку YouTube или Kick…",
      urlBtn: "Загрузить ссылку",
      urlHint: "YouTube и Kick · бесплатно, без аккаунта",
      orPick: "или выберите файл",
      browseBtn: "Выбрать видео",
      formats: "MP4 · MKV · MOV · WEBM · AVI · и другие",
      change: "Изменить",
      clear: "Очистить",
      clipSettings: "Настройки клипов",
      clipSettingsSub: "Настройте, что считать ярким моментом",
      clipLength: "Длительность клипа",
      secondsPerClip: "Секунд на клип",
      clipCount: "Количество клипов",
      maxClips: "Максимум клипов",
      sensitivity: "Чувствительность",
      calm: "Спокойно",
      actionPacked: "Много действия",
      preciseCuts: "Точная обрезка",
      preciseDesc: "Перекодировать для точности до кадра",
      preciseHint: "Отключите для гораздо более быстрого копирования",
      outputFolder: "Папка вывода",
      outputPlaceholder: "Рядом с видео",
      browse: "Обзор…",
      downloadSettings: "Загрузки",
      downloadSettingsSub: "Качество, ссылки и cookies",
      quality: "Максимальное качество",
      quality720: "720p — быстрее всего",
      quality1080: "1080p — баланс",
      qualityBest: "Лучшее доступное",
      qualityHint: "Выше качество — больше файлы и дольше загрузка",
      cookies: "Файл cookies (необязательно)",
      cookiesPlaceholder: "Файл cookies не выбран",
      choose: "Выбрать…",
      cookiesHint: "Нужен для приватных или возрастных видео",
      cache: "Кэш загрузок",
      clearDownloads: "Удалить скачанные видео",
      cacheHint: "Кэш позволяет мгновенно повторять обработку",
      appearance: "Внешний вид",
      appearanceSub: "Выберите тему и язык",
      theme: "Тема",
      themeHint: "Ваша текущая тема Aurora на месте — попробуйте другие 🌈",
      themeAurora: "Полярное сияние",
      themeMidnight: "Полночь",
      themeSunset: "Закат",
      themeForest: "Лес",
      themeDaylight: "День",
      language: "Язык",
      languageHint: "Арабский переключает макет справа налево",
      findBtn: "Найти лучшие моменты",
      openFolder: "Открыть папку вывода",
      progressWorking: "Работаем…",
      progressDownloading: "Скачивание видео…",
      progressAnalyzing: "Поиск лучших моментов…",
      progressExporting: "Экспорт клипов…",
      cancel: "Отмена",
      resultsEyebrow: "РЕЗУЛЬТАТЫ",
      resultsTitle: "Ваши яркие моменты",
      exportAll: "Экспортировать все клипы",
      playClip: "Воспроизвести клип",
      footerLocal: "Auto-Clipper · локальная обработка, ссылки скачиваются только по запросу",
      footerReady: "Готово",
      toastTheme: "Тема: {name} 🎨",
      toastLanguage: "Язык: {name} 🌍",
      toastOutput: "Папка вывода обновлена",
      toastCleared: "Очищено",
      toastLoaded: "Видео загружено",
      toastDownloading: "Скачивание видео…",
      toastExporting: "Экспорт клипов…",
      toastCancelling: "Отмена…",
      toastFfmpegMissing: "FFmpeg не найден. Установите его или укажите путь в настройках.",
      toastYtdlpMissing: "yt-dlp не установлен. Выполните: py -m pip install yt-dlp",
      toastCookies: "Файл cookies выбран",
      toastDownloadsCleared: "Кэш загрузок очищен",
      genericError: "Что-то пошло не так.",
      noAudio: "без звука",
      clipWord: "клип",
      startsAt: "начинается с",
      unitSeconds: "с",
      reasonTop: "Лучший момент",
      reasonAudio: "Пик звука",
      reasonMotion: "Быстрое действие",
      reasonScene: "Смена сцены",
      reasonSteady: "Ровный момент",
      originYouTube: "YouTube",
      originKick: "Kick",
      originFile: "Локальный файл",
      err_window: "Окно ещё не готово.",
      err_missing_file: "Этот файл не существует.",
      err_unsupported_file: "Неподдерживаемый тип файла. Выберите видео или аудио.",
      err_ffmpeg_missing: "FFmpeg не найден. Установите его или укажите путь в настройках.",
      err_media: "В этом файле нет читаемого медиапотока.",
      err_busy: "Задача уже выполняется.",
      err_no_source: "Сначала выберите видео или ссылку.",
      err_no_moments: "Сначала найдите яркие моменты.",
      err_no_output: "Папка вывода не выбрана.",
      err_output_failed: "Не удалось открыть папку или клип.",
      err_not_exported: "Экспортируйте клип перед воспроизведением.",
      err_missing_ytdlp: "yt-dlp не установлен. Выполните: py -m pip install yt-dlp",
      err_bad_url: "Это не похоже на корректную ссылку.",
      err_unsupported: "Поддерживаются только ссылки YouTube и Kick.",
      err_live: "Прямые трансляции не поддерживаются. Используйте завершённое видео или клип.",
      err_private: "Видео приватное, с возрастным ограничением или для участников. Добавьте файл cookies.txt.",
      err_geo: "Это видео недоступно в вашем регионе.",
      err_download_failed: "Не удалось скачать. Попробуйте обновить yt-dlp.",
      err_export_failed: "Ошибка экспорта.",
    },
  };

  const EXTRA_I18N = {
    en: {
      layout: "Export layout",
      layoutOriginal: "Original 16:9",
      layoutVertical: "Vertical 9:16",
      layoutHint: "Vertical reframes each clip around the action",
      queueTitle: "Batch queue",
      queueSub: "Paste many links or a playlist — every video is clipped automatically",
      queuePlaceholder: "One link per line…\nYouTube video, playlist or channel",
      queueAdd: "Add links",
      queueStart: "Start queue",
      queueStop: "Stop",
      queueClear: "Clear finished",
      queueEmpty: "Your queue is empty. Paste links above to get started.",
      queuePlaylistNote: "Found {count} videos in “{title}”",
      queueAdded: "Added {count}",
      queueSkipped: "Skipped {count} duplicates",
      queueAutoExport: "Export clips automatically",
      queuePlaylistLimit: "Videos per playlist",
      queueStatusPending: "Waiting",
      queueStatusDownloading: "Downloading",
      queueStatusAnalyzing: "Analyzing",
      queueStatusExporting: "Exporting",
      queueStatusDone: "Done",
      queueStatusError: "Failed",
      queueStatusCancelled: "Stopped",
      queueClips: "{count} clips",
      queueRemove: "Remove",
      queueDoneSummary: "Queue finished — {done} done, {failed} failed",
      toastQueueAdded: "Added {count} to the queue 🗂️",
      toastQueueStarted: "Queue started 🚀",
      toastQueueStopping: "Stopping the queue…",
      toastQueueCleared: "Finished queue items cleared 🧹",
      toastQueueDuplicate: "Those links are already queued.",
      err_empty_queue: "Add videos to the queue first.",
      err_empty_collection: "No downloadable videos were found in this playlist or channel.",
      err_duplicate: "Those links are already queued.",
      err_not_running: "The queue is not running.",
      err_missing_item: "That queue item is gone.",
      err_playlist: "That is a playlist or channel link. Add it in the Batch queue instead.",
      err_not_playlist: "That link is a single video. Add it directly instead.",
    },
    ar: {
      layout: "تخطيط التصدير",
      layoutOriginal: "أصلي 16:9",
      layoutVertical: "عمودي 9:16",
      layoutHint: "العمودي يعيد تأطير كل مقطع حول الحركة",
      queueTitle: "قائمة الدفعة",
      queueSub: "الصق عدة روابط أو قائمة تشغيل — كل فيديو يُقص تلقائيًا",
      queuePlaceholder: "رابط واحد في كل سطر…\nفيديو أو قائمة تشغيل أو قناة يوتيوب",
      queueAdd: "إضافة الروابط",
      queueStart: "بدء القائمة",
      queueStop: "إيقاف",
      queueClear: "مسح المكتمل",
      queueEmpty: "قائمتك فارغة. الصق الروابط أعلاه للبدء.",
      queuePlaylistNote: "تم العثور على {count} فيديو في «{title}»",
      queueAdded: "تمت إضافة {count}",
      queueSkipped: "تم تخطي {count} مكرر",
      queueAutoExport: "تصدير المقاطع تلقائيًا",
      queuePlaylistLimit: "فيديوهات لكل قائمة",
      queueStatusPending: "بالانتظار",
      queueStatusDownloading: "جارٍ التنزيل",
      queueStatusAnalyzing: "جارٍ التحليل",
      queueStatusExporting: "جارٍ التصدير",
      queueStatusDone: "تم",
      queueStatusError: "فشل",
      queueStatusCancelled: "متوقف",
      queueClips: "{count} مقطع",
      queueRemove: "إزالة",
      queueDoneSummary: "انتهت القائمة — {done} نجح، {failed} فشل",
      toastQueueAdded: "تمت إضافة {count} إلى القائمة 🗂️",
      toastQueueStarted: "بدأت القائمة 🚀",
      toastQueueStopping: "جارٍ إيقاف القائمة…",
      toastQueueCleared: "تم مسح عناصر القائمة المنتهية 🧹",
      toastQueueDuplicate: "هذه الروابط موجودة في القائمة بالفعل.",
      err_empty_queue: "أضف فيديوهات إلى القائمة أولًا.",
      err_empty_collection: "لم يتم العثور على فيديوهات قابلة للتنزيل في قائمة التشغيل أو القناة.",
      err_duplicate: "هذه الروابط موجودة في القائمة بالفعل.",
      err_not_running: "القائمة لا تعمل.",
      err_missing_item: "عنصر القائمة هذا لم يعد موجودًا.",
      err_playlist: "هذا رابط قائمة تشغيل أو قناة. أضفه في قائمة الدفعة بدلًا من ذلك.",
      err_not_playlist: "هذا الرابط لفيديو واحد. أضفه مباشرة.",
    },
    fr: {
      layout: "Mise en page",
      layoutOriginal: "Original 16:9",
      layoutVertical: "Vertical 9:16",
      layoutHint: "Le vertical recadre chaque clip autour de l’action",
      queueTitle: "File d’attente",
      queueSub: "Collez plusieurs liens ou une playlist — chaque vidéo est découpée automatiquement",
      queuePlaceholder: "Un lien par ligne…\nVidéo, playlist ou chaîne YouTube",
      queueAdd: "Ajouter les liens",
      queueStart: "Démarrer la file",
      queueStop: "Arrêter",
      queueClear: "Effacer les terminés",
      queueEmpty: "Votre file est vide. Collez des liens ci-dessus pour commencer.",
      queuePlaylistNote: "{count} vidéos trouvées dans « {title} »",
      queueAdded: "{count} ajoutée(s)",
      queueSkipped: "{count} doublon(s) ignoré(s)",
      queueAutoExport: "Exporter les clips automatiquement",
      queuePlaylistLimit: "Vidéos par playlist",
      queueStatusPending: "En attente",
      queueStatusDownloading: "Téléchargement",
      queueStatusAnalyzing: "Analyse",
      queueStatusExporting: "Exportation",
      queueStatusDone: "Terminé",
      queueStatusError: "Échec",
      queueStatusCancelled: "Arrêté",
      queueClips: "{count} clips",
      queueRemove: "Retirer",
      queueDoneSummary: "File terminée — {done} réussie(s), {failed} échouée(s)",
      toastQueueAdded: "{count} ajoutée(s) à la file 🗂️",
      toastQueueStarted: "File démarrée 🚀",
      toastQueueStopping: "Arrêt de la file…",
      toastQueueCleared: "Éléments terminés effacés 🧹",
      toastQueueDuplicate: "Ces liens sont déjà dans la file.",
      err_empty_queue: "Ajoutez d’abord des vidéos à la file.",
      err_empty_collection: "Aucune vidéo téléchargeable trouvée dans cette playlist ou chaîne.",
      err_duplicate: "Ces liens sont déjà dans la file.",
      err_not_running: "La file ne tourne pas.",
      err_missing_item: "Cet élément de la file a disparu.",
      err_playlist: "C’est un lien de playlist ou de chaîne. Ajoutez-le dans la file d’attente.",
      err_not_playlist: "Ce lien est une seule vidéo. Ajoutez-le directement.",
    },
    ru: {
      layout: "Формат экспорта",
      layoutOriginal: "Оригинал 16:9",
      layoutVertical: "Вертикальный 9:16",
      layoutHint: "Вертикальный формат кадрирует каждый клип по движению",
      queueTitle: "Очередь обработки",
      queueSub: "Вставьте ссылки или плейлист — каждое видео обработается автоматически",
      queuePlaceholder: "Одна ссылка на строку…\nВидео, плейлист или канал YouTube",
      queueAdd: "Добавить ссылки",
      queueStart: "Запустить очередь",
      queueStop: "Стоп",
      queueClear: "Очистить готовые",
      queueEmpty: "Очередь пуста. Вставьте ссылки выше, чтобы начать.",
      queuePlaylistNote: "Найдено видео: {count} в «{title}»",
      queueAdded: "Добавлено: {count}",
      queueSkipped: "Пропущено дублей: {count}",
      queueAutoExport: "Экспортировать клипы автоматически",
      queuePlaylistLimit: "Видео из плейлиста",
      queueStatusPending: "Ожидает",
      queueStatusDownloading: "Скачивание",
      queueStatusAnalyzing: "Анализ",
      queueStatusExporting: "Экспорт",
      queueStatusDone: "Готово",
      queueStatusError: "Ошибка",
      queueStatusCancelled: "Остановлено",
      queueClips: "Клипов: {count}",
      queueRemove: "Убрать",
      queueDoneSummary: "Очередь завершена — готово: {done}, ошибок: {failed}",
      toastQueueAdded: "Добавлено в очередь: {count} 🗂️",
      toastQueueStarted: "Очередь запущена 🚀",
      toastQueueStopping: "Останавливаем очередь…",
      toastQueueCleared: "Готовые элементы очищены 🧹",
      toastQueueDuplicate: "Эти ссылки уже в очереди.",
      err_empty_queue: "Сначала добавьте видео в очередь.",
      err_empty_collection: "В этом плейлисте или канале нет доступных для скачивания видео.",
      err_duplicate: "Эти ссылки уже в очереди.",
      err_not_running: "Очередь не запущена.",
      err_missing_item: "Этого элемента очереди больше нет.",
      err_playlist: "Это ссылка на плейлист или канал. Добавьте её в очередь обработки.",
      err_not_playlist: "Эта ссылка ведёт на одно видео. Добавьте её напрямую.",
    },
  };

  Object.keys(EXTRA_I18N).forEach((lang) => {
    if (I18N[lang]) Object.assign(I18N[lang], EXTRA_I18N[lang]);
  });

  let api = null;
  let currentLang = "en";
  let currentTheme = "aurora";
  let lastSignature = "";
  let lastStatus = "";
  let lastQueueSignature = "";
  let currentLayout = "original";
  let healthNotified = false;
  let toastTimer = null;
  let themeTimer = null;

  function t(key, vars) {
    const dict = I18N[currentLang] || I18N.en;
    let value = dict[key];
    if (value === undefined) value = I18N.en[key];
    if (value === undefined) value = key;
    if (vars) {
      Object.keys(vars).forEach((name) => {
        value = value.split("{" + name + "}").join(vars[name]);
      });
    }
    return value;
  }

  function storageGet(key) {
    try {
      return localStorage.getItem(key) || "";
    } catch (error) {
      return "";
    }
  }

  function storageSet(key, value) {
    try {
      localStorage.setItem(key, value);
    } catch (error) {
      /* ignore */
    }
  }

  function setLanguage(lang, persist) {
    if (!LANGUAGES.includes(lang)) lang = "en";
    currentLang = lang;
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.body.classList.toggle("rtl", lang === "ar");
    document.querySelectorAll("[data-i18n]").forEach((element) => {
      element.textContent = t(element.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
      element.placeholder = t(element.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((element) => {
      element.title = t(element.dataset.i18nTitle);
    });
    $("#language-select").value = lang;
    storageSet("ac-lang", lang);
    lastSignature = "";
    lastQueueSignature = "";
    if (persist && api) call("update_settings", { language: lang }).catch(() => {});
  }

  function themeName(theme) {
    return t(THEME_KEYS[theme] || "themeAurora");
  }

  function applyTheme(theme, persist) {
    if (!THEMES.includes(theme)) theme = "aurora";
    currentTheme = theme;
    document.documentElement.dataset.theme = theme;
    document.querySelectorAll(".theme-card").forEach((card) => {
      const active = card.dataset.theme === theme;
      card.classList.toggle("active", active);
      card.setAttribute("aria-pressed", active ? "true" : "false");
    });
    storageSet("ac-theme", theme);
    if (persist) {
      document.documentElement.classList.add("theme-switching");
      clearTimeout(themeTimer);
      themeTimer = setTimeout(() => {
        document.documentElement.classList.remove("theme-switching");
      }, 850);
      if (api) call("update_settings", { theme: theme }).catch(() => {});
      toast(t("toastTheme", { name: themeName(theme) }));
    }
  }

  function boot() {
    const storedTheme = storageGet("ac-theme");
    const storedLang = storageGet("ac-lang");
    applyTheme(storedTheme || "aurora", false);
    setLanguage(storedLang || "en", false);
    if (window.pywebview && window.pywebview.api) {
      api = window.pywebview.api;
      bindEvents();
      refreshHealth();
      setInterval(poll, 320);
      poll();
    } else {
      setTimeout(boot, 60);
    }
  }

  async function call(name, ...args) {
    if (!api) throw new Error("The app bridge is not ready yet.");
    return await api[name](...args);
  }

  function toast(message, isError) {
    const element = $("#toast");
    element.textContent = message;
    element.classList.toggle("error", Boolean(isError));
    element.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => element.classList.remove("show"), 3400);
  }

  function resultMessage(result) {
    const key = "err_" + result.code;
    const dict = I18N[currentLang] || I18N.en;
    const translated = dict[key] || I18N.en[key];
    let message = translated || result.error || t("genericError");
    if (translated && result.code === "download_failed" && result.error) {
      message += " " + result.error;
    }
    return message;
  }

  function handleResult(result, successMessage) {
    if (!result) return false;
    if (result.ok === false && !result.cancelled) {
      toast(resultMessage(result), true);
      return false;
    }
    if (result.cancelled) return false;
    if (successMessage) toast(successMessage);
    return true;
  }

  function fmtTime(seconds) {
    const total = Math.max(0, Math.round(Number(seconds) || 0));
    const m = Math.floor(total / 60);
    const s = total % 60;
    return m + ":" + String(s).padStart(2, "0");
  }

  function fmtDuration(seconds) {
    const total = Math.max(0, Math.round(Number(seconds) || 0));
    const h = Math.floor(total / 3600);
    const m = Math.floor((total % 3600) / 60);
    const s = total % 60;
    return h
      ? h + ":" + String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0")
      : m + ":" + String(s).padStart(2, "0");
  }

  function settings() {
    return {
      clip_length: Number($("length-input").value),
      max_clips: Number($("count-input").value),
      sensitivity: Number($("sensitivity-input").value),
      accurate: $("accurate-input").checked,
    };
  }

  function paintRange(input) {
    const min = Number(input.min);
    const max = Number(input.max);
    const value = Number(input.value);
    const percent = ((value - min) / Math.max(1, max - min)) * 100;
    input.style.setProperty("--fill", percent + "%");
  }

  // ---------- Rendering ----------
  async function poll() {
    try {
      const state = await call("get_state");
      if (state) render(state);
    } catch (error) {
      // Bridge may be restarting; keep polling quietly.
    }
  }

  function render(state) {
    const busy =
      Boolean(state.queue_running) ||
      state.status === "analyzing" ||
      state.status === "exporting" ||
      state.status === "downloading";

    // Health indicators
    const health = state.ffmpeg || {};
    const pill = $("#health-pill");
    pill.classList.remove("checking", "ok", "missing");
    if (health.available) {
      pill.classList.add("ok");
      $("#health-text").textContent = t("healthReady");
      if (health.version) pill.title = health.version;
    } else {
      pill.classList.add("missing");
      $("#health-text").textContent = t("healthMissing");
      if (!healthNotified) {
        healthNotified = true;
        toast(t("toastFfmpegMissing"), true);
      }
    }

    const ytdlp = health.ytdlp || {};
    const ytPill = $("#ytdlp-pill");
    ytPill.classList.remove("checking", "ok", "missing");
    if (ytdlp.available) {
      ytPill.classList.add("ok");
      $("#ytdlp-text").textContent = t("healthYtdlpReady");
      if (ytdlp.version) ytPill.title = "yt-dlp " + ytdlp.version;
    } else {
      ytPill.classList.add("missing");
      $("#ytdlp-text").textContent = t("healthYtdlpMissing");
    }

    // Source file
    if (state.source) {
      $("#empty-state").classList.add("hidden");
      $("#file-state").classList.remove("hidden");
      $("#file-name").textContent = state.source.name || "Video";
      $("#file-name").title = state.source.name || "Video";
      const origin = $("#file-origin");
      if (state.source.origin === "url") {
        const isKick = /kick\.com/i.test(state.source.url || "");
        origin.textContent = isKick ? t("originKick") : t("originYouTube");
        origin.classList.toggle("kick", isKick);
        origin.classList.remove("hidden");
      } else {
        origin.classList.add("hidden");
      }
      const bits = [];
      if (state.source.duration) bits.push(fmtDuration(state.source.duration));
      if (state.source.width) bits.push(state.source.width + "×" + state.source.height);
      if (state.source.size_text) bits.push(state.source.size_text);
      if (!state.source.has_audio) bits.push(t("noAudio"));
      $("#file-meta").textContent = bits.join("  ·  ");
      $("#stat-time").textContent = fmtDuration(state.source.duration);
    } else {
      $("#empty-state").classList.remove("hidden");
      $("#file-state").classList.add("hidden");
      $("#stat-time").textContent = "—";
    }
    $("#stat-clips").textContent =
      state.moments && state.moments.length ? state.moments.length : "—";

    // Settings mirror
    const s = state.settings || {};
    if (s.theme && s.theme !== currentTheme) applyTheme(s.theme, false);
    if (s.language && s.language !== currentLang) setLanguage(s.language, false);
    if (document.activeElement !== $("#length-input")) {
      $("#length-input").value = s.clip_length || 20;
      $("#length-value").textContent = (s.clip_length || 20) + t("unitSeconds");
      paintRange($("#length-input"));
    }
    if (document.activeElement !== $("#count-input")) {
      $("#count-input").value = s.max_clips || 5;
      $("#count-value").textContent = s.max_clips || 5;
      paintRange($("#count-input"));
    }
    if (document.activeElement !== $("#sensitivity-input")) {
      $("#sensitivity-input").value = s.sensitivity == null ? 65 : s.sensitivity;
      $("#sensitivity-value").textContent = (s.sensitivity == null ? 65 : s.sensitivity) + "%";
      paintRange($("#sensitivity-input"));
    }
    $("#accurate-input").checked = s.accurate !== false;
    $("#quality-select").value = String(s.max_height == null ? 1080 : s.max_height);
    $("#layout-select").value = s.layout === "vertical" ? "vertical" : "original";
    currentLayout = s.layout === "vertical" ? "vertical" : "original";
    if (document.activeElement !== $("#playlist-limit-select")) {
      $("#playlist-limit-select").value = String(s.playlist_limit || 10);
    }
    $("#auto-export-input").checked = s.auto_export !== false;
    if (document.activeElement !== $("#cookies-input")) {
      $("#cookies-input").value = s.cookies_file || "";
    }
    if (document.activeElement !== $("#output-input")) {
      $("#output-input").value = s.output_dir || "";
    }

    // Progress
    $("#progress-panel").classList.toggle("hidden", !busy);
    if (busy) {
      let stage = state.stage || t("progressWorking");
      if (state.status === "downloading") stage = t("progressDownloading");
      else if (state.status === "analyzing") stage = t("progressAnalyzing");
      else if (state.status === "exporting") stage = t("progressExporting");
      $("#progress-stage").textContent = stage;
      $("#progress-message").textContent =
        state.status === "downloading" ? state.message || "" : "";
      $("#progress-percent").textContent = (state.progress || 0) + "%";
      $("#progress-bar").style.width = (state.progress || 0) + "%";
    }

    // Error
    if (state.status === "error" && (state.error || state.error_code)) {
      const key = state.error_code ? "err_" + state.error_code : "";
      const translated = key && (I18N[currentLang][key] || I18N.en[key]);
      let message = translated ? t(key) : state.error;
      if (translated && state.error_code === "download_failed" && state.error) {
        message += " " + state.error;
      }
      $("#error-box").textContent = message;
      $("#error-box").classList.remove("hidden");
    } else {
      $("#error-box").classList.add("hidden");
    }

    // Buttons
    $("#find-btn").disabled = busy || !state.source;
    $("#export-btn").disabled = busy || !state.moments || state.moments.length === 0;
    $("#cancel-btn").disabled = !busy;
    $("#browse-btn").disabled = busy;
    $("#change-btn").disabled = busy;
    $("#clear-btn").disabled = busy;
    $("#url-btn").disabled = busy;
    $("#url-input").disabled = busy;
    $("#cookies-btn").disabled = busy;
    $("#clear-downloads-btn").disabled = busy;
    $("#layout-select").disabled = busy;
    const queueSummary = state.queue_summary || {};
    const queueRunning = Boolean(state.queue_running);
    $("#queue-add-btn").disabled = busy;
    $("#queue-input").disabled = busy;
    $("#queue-start-btn").disabled = busy || !queueSummary.pending;
    $("#queue-stop-btn").disabled = !queueRunning;
    $("#queue-clear-btn").disabled = !(
      queueSummary.done ||
      queueSummary.failed ||
      queueSummary.cancelled
    );
    $("#footer-status").textContent = busy ? t("progressWorking") : t("footerReady");
    renderQueue(state, busy);

    // Download finished -> the source card appears.
    if (
      lastStatus === "downloading" &&
      state.status === "idle" &&
      state.source &&
      !queueRunning
    ) {
      toast(t("toastLoaded"));
    }
    lastStatus = state.status;

    // Results
    const moments = state.moments || [];
    const exported = state.exported || [];
    const signature =
      currentLang +
      "|" +
      moments.map((m) => [m.index, m.start, m.score].join(":")).join("|") +
      "#" +
      exported.length;
    $("#results").classList.toggle("hidden", moments.length === 0);
    if (signature !== lastSignature) {
      lastSignature = signature;
      renderClips(moments, exported);
    }
  }

  function reasonText(reason) {
    return REASON_KEYS[reason] ? t(REASON_KEYS[reason]) : reason;
  }

  function renderClips(moments, exported) {
    const grid = $("#clip-grid");
    grid.innerHTML = "";
    moments.forEach((moment) => {
      const card = document.createElement("article");
      card.className = "clip-card";
      const focus = Number(moment.focus);
      const focusSpot = Number.isFinite(focus) ? Math.min(0.92, Math.max(0.08, focus)) : 0.5;
      const frameClass = currentLayout === "vertical" ? "thumb vertical" : "thumb";
      const thumb = moment.thumbnail
        ? '<div class="' + frameClass + '" style="background-image:url(\'' + moment.thumbnail + '\');background-position:' + (focusSpot * 100).toFixed(1) + '% center;">'
        : '<div class="thumb"><span class="thumb-icon">▶</span>';
      const chips = (moment.reasons || [])
        .map(
          (reason, i) =>
            '<span class="chip' +
            (i === 0 ? " primary" : "") +
            '">' +
            escapeHtml(reasonText(reason)) +
            "</span>"
        )
        .join("");
      const isExported = exported.some((item) => item.index === moment.index);
      card.innerHTML =
        thumb +
        '<span class="rank">#' + moment.index + "</span>" +
        '<span class="score">' + (moment.score || 0) + " / 100</span>" +
        (currentLayout === "vertical" ? '<span class="layout-badge">9:16</span>' : "") +
        "</div>" +
        '<div class="clip-body">' +
        '<div class="clip-time">' + fmtTime(moment.start) + " – " + fmtTime(moment.end) + "</div>" +
        '<div class="clip-duration">' +
        fmtTime(moment.duration) +
        " " +
        t("clipWord") +
        " · " +
        t("startsAt") +
        " " +
        fmtTime(moment.start) +
        "</div>" +
        '<div class="reasons">' + chips + "</div>" +
        '<div class="clip-actions">' +
        '<button class="btn btn-soft" data-action="play" data-index="' +
        moment.index +
        '"' +
        (isExported ? "" : " disabled") +
        ">" +
        t("playClip") +
        "</button>" +
        "</div></div>";
      grid.appendChild(card);
    });
  }

  function queueStatusText(status) {
    return t(QUEUE_STATUS_KEYS[status] || "queueStatusPending");
  }

  function renderQueue(state, busy) {
    const queue = state.queue || [];
    const summary = state.queue_summary || {};
    const note = $("#queue-note");
    const list = $("#queue-list");

    if (summary.total) {
      const parts = [];
      if (summary.done) parts.push("✅ " + summary.done + " " + t("queueStatusDone"));
      if (summary.failed) parts.push("❌ " + summary.failed + " " + t("queueStatusError"));
      if (summary.cancelled) parts.push("⏹️ " + summary.cancelled + " " + t("queueStatusCancelled"));
      if (summary.pending) parts.push("⏳ " + summary.pending + " " + t("queueStatusPending"));
      if (summary.clips) parts.push("🎬 " + summary.clips);
      note.textContent = parts.join("   ·   ");
      note.classList.remove("hidden");
    } else {
      note.classList.add("hidden");
    }

    if (!queue.length) {
      const emptySignature = "empty|" + currentLang;
      if (emptySignature === lastQueueSignature) return;
      lastQueueSignature = emptySignature;
      list.innerHTML =
        '<li class="queue-empty">' + escapeHtml(t("queueEmpty")) + "</li>";
      return;
    }

    const signature =
      currentLang +
      "|" +
      queue
        .map((item) =>
          [
            item.id,
            item.status,
            item.progress,
            item.clips,
            item.title,
            item.message,
            item.error,
          ].join(":")
        )
        .join("|");
    if (signature === lastQueueSignature) return;
    lastQueueSignature = signature;

    list.innerHTML = "";
    queue.forEach((item) => {
      const status = item.status || "pending";
      const active = ["downloading", "analyzing", "exporting"].includes(status);
      const row = document.createElement("li");
      row.className =
        "queue-item" +
        (active ? " active" : "") +
        (status === "error" ? " failed" : "");
      row.dataset.status = status;
      const title = item.title || item.url || "";
      const meta = [];
      if (item.clips) meta.push(t("queueClips", { count: item.clips }));
      if (item.message) meta.push(item.message);
      row.innerHTML =
        '<span class="queue-emoji" aria-hidden="true">' +
        (QUEUE_EMOJI[status] || "⏳") +
        "</span>" +
        '<div class="queue-main">' +
        '<div class="queue-name" title="' +
        escapeHtml(item.url || title) +
        '">' +
        escapeHtml(title) +
        "</div>" +
        '<div class="queue-subline">' +
        '<span class="queue-status">' +
        escapeHtml(queueStatusText(status)) +
        "</span>" +
        (meta.length ? "<span>" + escapeHtml(meta.join(" · ")) + "</span>" : "") +
        "</div>" +
        (status === "error" && item.error
          ? '<div class="queue-error">' + escapeHtml(item.error) + "</div>"
          : "") +
        (active
          ? '<div class="queue-track"><div class="queue-fill" style="width:' +
            Math.max(0, Math.min(100, Number(item.progress) || 0)) +
            '%"></div></div>'
          : "") +
        "</div>" +
        '<button class="queue-remove" type="button" data-queue-id="' +
        escapeHtml(item.id) +
        '" title="' +
        escapeHtml(t("queueRemove")) +
        '"' +
        (active || busy ? " disabled" : "") +
        ">✕</button>";
      list.appendChild(row);
    });
  }

  function escapeHtml(value) {
    return String(value).replace(
      /[&<>"']/g,
      (char) =>
        ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char])
    );
  }

  async function refreshHealth() {
    try {
      const info = await call("get_health");
      if (info && info.version) {
        $("#health-pill").title = info.version;
      }
      if (info && info.ytdlp && info.ytdlp.version) {
        $("#ytdlp-pill").title = "yt-dlp " + info.ytdlp.version;
      }
    } catch (error) {
      // handled by polling
    }
  }

  // ---------- Events ----------
  function bindEvents() {
    ["length-input", "count-input", "sensitivity-input"].forEach((id) => {
      paintRange($(id));
      $(id).addEventListener("input", (event) => {
        const labels = {
          "length-input": "length-value",
          "count-input": "count-value",
          "sensitivity-input": "sensitivity-value",
        };
        const suffix = id === "length-input" ? t("unitSeconds") : id === "sensitivity-input" ? "%" : "";
        $(labels[id]).textContent = event.target.value + suffix;
        paintRange(event.target);
      });
      $(id).addEventListener("change", () => call("update_settings", settings()).catch(() => {}));
    });

    $("#accurate-input").addEventListener("change", () =>
      call("update_settings", settings()).catch(() => {})
    );

    $("#browse-btn").addEventListener("click", chooseFile);
    $("#change-btn").addEventListener("click", chooseFile);
    $("#drop-zone").addEventListener("click", (event) => {
      if (
        !event.target.closest("button") &&
        !event.target.closest("input") &&
        !event.target.closest(".link-row")
      ) {
        chooseFile();
      }
    });
    ["dragenter", "dragover"].forEach((eventName) =>
      $("#drop-zone").addEventListener(eventName, (event) => {
        event.preventDefault();
        $("#drop-zone").classList.add("dragging");
      })
    );
    ["dragleave", "dragend"].forEach((eventName) =>
      $("#drop-zone").addEventListener(eventName, () =>
        $("#drop-zone").classList.remove("dragging")
      )
    );

    $("#url-btn").addEventListener("click", loadUrl);
    $("#url-input").addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        loadUrl();
      }
    });

    $("#clear-btn").addEventListener("click", async () => {
      const result = await call("clear");
      if (handleResult(result)) {
        lastSignature = "";
        toast(t("toastCleared"));
      }
    });

    $("#output-btn").addEventListener("click", async () => {
      const result = await call("browse_output_folder");
      if (handleResult(result)) {
        $("#output-input").value = (result.settings || {}).output_dir || "";
        toast(t("toastOutput"));
      }
    });

    $("#cookies-btn").addEventListener("click", async () => {
      const result = await call("browse_cookies_file");
      if (handleResult(result)) {
        $("#cookies-input").value = result.cookies_file || "";
        toast(t("toastCookies"));
      }
    });

    $("#clear-downloads-btn").addEventListener("click", async () => {
      const result = await call("clear_downloads");
      handleResult(result, t("toastDownloadsCleared"));
    });

    $("#quality-select").addEventListener("change", (event) => {
      call("update_settings", { max_height: Number(event.target.value) }).catch(() => {});
    });

    $("#layout-select").addEventListener("change", (event) => {
      currentLayout = event.target.value === "vertical" ? "vertical" : "original";
      lastSignature = "";
      call("update_settings", { layout: currentLayout }).catch(() => {});
    });

    $("#playlist-limit-select").addEventListener("change", (event) => {
      call("update_settings", { playlist_limit: Number(event.target.value) }).catch(() => {});
    });

    $("#auto-export-input").addEventListener("change", (event) => {
      call("update_settings", { auto_export: event.target.checked }).catch(() => {});
    });

    $("#queue-add-btn").addEventListener("click", addQueueLinks);
    $("#queue-input").addEventListener("keydown", (event) => {
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        event.preventDefault();
        addQueueLinks();
      }
    });
    $("#queue-start-btn").addEventListener("click", startQueue);
    $("#queue-stop-btn").addEventListener("click", async () => {
      const result = await call("stop_queue");
      handleResult(result, t("toastQueueStopping"));
    });
    $("#queue-clear-btn").addEventListener("click", async () => {
      const result = await call("clear_queue");
      if (handleResult(result)) {
        lastQueueSignature = "";
        toast(t("toastQueueCleared"));
      }
    });
    $("#queue-list").addEventListener("click", async (event) => {
      const button = event.target.closest("button[data-queue-id]");
      if (!button || button.disabled) return;
      const result = await call("remove_queue_item", button.dataset.queueId);
      if (handleResult(result)) lastQueueSignature = "";
    });

    $("#settings-btn").addEventListener("click", () => {
      document.querySelectorAll(".tool-panel").forEach((panel) => panel.classList.toggle("hidden"));
    });

    $("#find-btn").addEventListener("click", async () => {
      const result = await call("analyze", settings());
      handleResult(result);
    });

    $("#export-btn").addEventListener("click", async () => {
      const result = await call("export_clips", settings());
      if (handleResult(result)) toast(t("toastExporting"));
    });

    $("#cancel-btn").addEventListener("click", async () => {
      const result = await call("cancel");
      handleResult(result, t("toastCancelling"));
    });

    $("#open-folder-btn").addEventListener("click", async () => {
      const result = await call("open_folder");
      handleResult(result);
    });

    $("#clip-grid").addEventListener("click", async (event) => {
      const button = event.target.closest('button[data-action="play"]');
      if (!button || button.disabled) return;
      const result = await call("open_clip", Number(button.dataset.index));
      handleResult(result);
    });

    $("#theme-grid").addEventListener("click", (event) => {
      const card = event.target.closest("[data-theme]");
      if (!card) return;
      applyTheme(card.dataset.theme, true);
    });

    $("#language-select").addEventListener("change", (event) => {
      setLanguage(event.target.value, true);
      toast(t("toastLanguage", { name: LANGUAGE_NAMES[event.target.value] || "" }));
    });
  }

  async function loadUrl() {
    const input = $("#url-input");
    const url = input.value.trim();
    if (!url) {
      input.focus();
      toast(t("urlPlaceholder"), true);
      return;
    }
    const result = await call("load_url", url);
    if (handleResult(result)) {
      lastSignature = "";
      input.value = "";
      toast(t("toastDownloading"));
    }
  }

  async function addQueueLinks() {
    const input = $("#queue-input");
    const text = input.value.trim();
    if (!text) {
      input.focus();
      toast(t("queuePlaceholder"), true);
      return;
    }
    input.disabled = true;
    try {
      const result = await call("add_to_queue", text, {
        playlist_limit: Number($("#playlist-limit-select").value),
        auto_export: $("#auto-export-input").checked,
      });
      if (!result) return;
      if (result.ok) {
        input.value = "";
        const bits = [t("queueAdded", { count: result.added })];
        if (result.skipped) bits.push(t("queueSkipped", { count: result.skipped }));
        (result.expanded || []).forEach((entry) => {
          bits.push(
            t("queuePlaylistNote", {
              count: entry.count,
              title: entry.title || entry.url,
            })
          );
        });
        (result.errors || []).forEach((entry) => {
          bits.push("⚠️ " + resultMessage(entry));
        });
        toast(bits.join(" · "));
        lastQueueSignature = "";
      } else {
        const first = (result.errors && result.errors[0]) || result;
        toast(
          resultMessage({
            code: first.code || result.code,
            error: first.error || result.error,
          }),
          true
        );
      }
    } finally {
      input.disabled = false;
    }
  }

  async function startQueue() {
    await call("update_settings", settings()).catch(() => {});
    const result = await call("start_queue");
    if (handleResult(result, t("toastQueueStarted"))) lastQueueSignature = "";
  }

  async function chooseFile() {
    const result = await call("browse_file");
    if (handleResult(result)) {
      lastSignature = "";
      toast(t("toastLoaded") + ": " + (result.source ? result.source.name : ""));
    }
  }

  boot();
})();
