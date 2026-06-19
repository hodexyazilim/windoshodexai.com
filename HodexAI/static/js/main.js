/* ====================================================
   HODEX AI - DİNAMİK ARAYÜZ MOTORU (JAVASCRIPT)
==================================================== */

let ttsEnabled = true;
let synth = window.speechSynthesis;
let continuousMicActive = false;
let recEngine = null;
let isHodexSpeaking = false;

// 1. Sayfa Yüklendiğinde
document.addEventListener("DOMContentLoaded", () => {
    if (window.location.protocol === "file:") {
        alert("⚠️ ÖNEMLİ SİSTEM UYARISI ⚠️\n\nHODEX Siber Asistan'ı doğrudan 'index.html' dosyasına tıklayarak açtınız. Bu şekilde açıldığında arka plandaki Python Yapay Zeka sunucusu çalışmaz!\n\nLütfen bu sayfayı kapatın ve klasördeki 'baslat.py' veya 'start.bat' dosyasına çift tıklayarak HODEX'i başlatın.");
        document.getElementById("chat-input").disabled = true;
        document.getElementById("btn-send").disabled = true;
        document.getElementById("voice-status-text").textContent = "UYARI: LÜTFEN 'BASLAT.PY' İLE AÇIN!";
        appendMessage("SİSTEM TEŞHİSİ", "HATA: Asistanı doğrudan index.html ile açtınız. AI beyniyle iletişim kurabilmem için lütfen bu tarayıcıyı kapatıp klasördeki 'baslat.py' veya 'start.bat' dosyasına çift tıklayarak çalıştırın.", "ai-msg");
        return;
    }

    startLiveClock();
    fetchSystemStats();
    setInterval(fetchSystemStats, 5000);
    
    loadMemories();
    loadSettings();

    // Event Listeners
    document.getElementById("btn-about").addEventListener("click", () => openModal("modal-about"));
    document.getElementById("btn-memories").addEventListener("click", () => openModal("modal-memories"));
    document.getElementById("btn-settings").addEventListener("click", () => openModal("modal-settings"));
    
    document.querySelectorAll(".close-modal").forEach(btn => {
        btn.addEventListener("click", () => {
            document.getElementById("modal-memories").classList.remove("active");
            document.getElementById("modal-settings").classList.remove("active");
            document.getElementById("modal-about").classList.remove("active");
            if (document.getElementById("modal-update")) document.getElementById("modal-update").classList.remove("active");
        });
    });

    document.getElementById("btn-send").addEventListener("click", sendChatMessage);
    document.getElementById("chat-input").addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendChatMessage();
    });

    // Sesli Giriş Dinleyicileri (Radar Core ve Manuel Buton)
    document.getElementById("mic-trigger").addEventListener("click", manualMicToggle);
});

// --- CANLI SAAT VE TARİH ---
function startLiveClock() {
    const updateTime = () => {
        const now = new Date();
        const hours = String(now.getHours()).padStart(2, "0");
        const minutes = String(now.getMinutes()).padStart(2, "0");
        document.getElementById("live-time").textContent = `${hours}:${minutes}`;

        const days = ["PAZAR", "PAZARTESİ", "SALI", "ÇARŞAMBA", "PERŞEMBE", "CUMA", "CUMARTESİ"];
        const months = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"];
        
        const dayName = days[now.getDay()];
        const dayNum = now.getDate();
        const monthName = months[now.getMonth()];
        const year = now.getFullYear();

        document.getElementById("live-date").textContent = `${dayName}, ${dayNum} ${monthName} ${year}`;
    };
    
    updateTime();
    setInterval(updateTime, 1000);
}

// --- BİLGİSAYAR TEŞHİSLERİNİ GÜNCELLEME ---
async function fetchSystemStats() {
    try {
        const res = await fetch("/api/stats");
        const data = await res.json();
        
        if (data.cpu_percent !== undefined) {
            document.getElementById("stat-cpu").style.width = `${data.cpu_percent}%`;
            document.getElementById("stat-cpu-val").textContent = `%${data.cpu_percent}`;

            document.getElementById("stat-ram").style.width = `${data.ram_percent}%`;
            document.getElementById("stat-ram-val").textContent = `${data.ram_used_gb}/${data.ram_total_gb} GB`;

            document.getElementById("stat-disk").style.width = `${data.disk_percent}%`;
            document.getElementById("stat-disk-val").textContent = `%${data.disk_percent}`;
        }
    } catch (err) {
        console.error("Sistem verisi alınamadı:", err);
    }
}

// --- SESLİ KOMUT TANIMA (SÜREKLİ ARKA PLANDA DİNLEME MOTORU) ---
function initSpeechEngine() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        alert("Tarayıcınız sürekli ses tanımayı desteklemiyor. Lütfen güncel Chrome veya Edge kullanın.");
        return null;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = new SpeechRecognition();

    rec.lang = 'tr-TR';
    rec.continuous = true;  // SÜREKLİ ARKA PLANDA DİNLEME AKTİF!
    rec.interimResults = false;
    rec.maxAlternatives = 1;

    rec.onstart = () => {
        continuousMicActive = true;
        updateMicUI(true);
    };

    rec.onresult = (event) => {
        if (isHodexSpeaking) return; // HODEX kendi yanıtını okurken mikrofon kendi sesini duyup komut sanmasın!

        const lastIdx = event.results.length - 1;
        const transcript = event.results[lastIdx][0].transcript.trim();
        const transcriptLower = transcript.toLowerCase();

        document.getElementById("voice-status-text").textContent = `ALGILANDI: "${transcript}"`;

        // SESLE MİKROFONU KAPATMA KOMUTU KONTROLÜ!
        if (transcriptLower.includes("mikrofonu kapat") || transcriptLower.includes("dinlemeyi durdur") || transcriptLower.includes("mikrofon kapat")) {
            appendMessage("KULLANICIMIZ", transcript, "user-msg");
            appendMessage("HODEX AI", "Mikrofon sürekli dinleme modu sesli komutunuzla başarıyla kapatıldı.", "ai-msg");
            speakText("Mikrofon sürekli dinleme modu kapatıldı.");
            setContinuousMic(false);
            return;
        }

        if (transcript) {
            document.getElementById("chat-input").value = transcript;
            sendChatMessage(); // Otonom Gönder
        }
    };

    rec.onerror = (event) => {
        console.warn("Speech recognition hatası/kesintisi:", event.error);
    };

    rec.onend = () => {
        // Eğer sürekli dinleme modu hala aktifse kendini otonom olarak yeniden başlat! (Kesintisiz döngü)
        if (continuousMicActive) {
            setTimeout(() => {
                if (continuousMicActive && recEngine) {
                    try { recEngine.start(); } catch(e){}
                }
            }, 300);
        } else {
            updateMicUI(false);
        }
    };

    return rec;
}

function setContinuousMic(state) {
    if (state) {
        if (!recEngine) recEngine = initSpeechEngine();
        if (recEngine) {
            try { recEngine.start(); } catch(e){}
            continuousMicActive = true;
            updateMicUI(true);
            speakText("Mikrofon sürekli dinleme modu aktif edildi. Ben arka planda çalışırken dilediğiniz an komut verebilirsiniz.");
        }
    } else {
        continuousMicActive = false;
        if (recEngine) {
            try { recEngine.stop(); } catch(e){}
        }
        updateMicUI(false);
    }
}

function manualMicToggle() {
    setContinuousMic(!continuousMicActive);
}

function updateMicUI(isActive) {
    const toggleBtn = document.getElementById("btn-toggle-mic");
    const micWave = document.getElementById("mic-trigger");
    const statusText = document.getElementById("voice-status-text");

    if (isActive) {
        toggleBtn.className = "mic-toggle-btn active";
        toggleBtn.innerHTML = `<i class="fa-solid fa-microphone" style="animation: pulseGlow 1s infinite;"></i> MİKROFON: AÇIK`;
        micWave.classList.add("listening");
        statusText.textContent = "SÜREKLİ DİNLEME AKTİF (Kapatmak için 'Mikrofonu kapat' deyin)";
    } else {
        toggleBtn.className = "mic-toggle-btn closed";
        toggleBtn.innerHTML = `<i class="fa-solid fa-microphone-slash"></i> MİKROFON: KAPALI`;
        micWave.classList.remove("listening");
        statusText.textContent = "MİKROFON KAPALI (Açmak için butona veya radara tıklayın)";
    }
}

// --- SESLİ OKUMA (TEXT-TO-SPEECH) ---
function toggleTTS() {
    ttsEnabled = !ttsEnabled;
    const ttsIcon = document.getElementById("tts-icon");
    if (ttsEnabled) {
        ttsIcon.classList.add("active");
        ttsIcon.className = "fa-solid fa-volume-high active";
        speakText("Sesli bildirimler aktif edildi.");
    } else {
        ttsIcon.classList.remove("active");
        ttsIcon.className = "fa-solid fa-volume-xmark";
        if (synth && synth.speaking) synth.cancel();
    }
}

function speakText(text) {
    if (!ttsEnabled || !text) return;

    const voiceMode = currentSettings.voice_type || "alpha";

    // 🌟 1. YENİ İNSANCIL STÜDYO SESİ MOTORU (Bulut Neural MP3 Akışı)
    if (voiceMode === "human") {
        const pureText = text.replace(/!\[.*?\]\(.*?\)/g, "").replace(/\[.*?\]/g, "").replace(/([#*_\-\|\{\}])/g, "").trim();
        if (!pureText) return;

        isHodexSpeaking = true; // HODEX kendisi konuşurken kendi sesini duyup komut sanmasın diye dinlemeyi geçici sustur
        const neuralAudio = new Audio('/api/tts?text=' + encodeURIComponent(pureText));
        
        neuralAudio.onended = () => {
            isHodexSpeaking = false; // Konuşması bitince dinlemeyi geri aç
        };

        neuralAudio.play().catch(err => {
            console.warn("İnsancıl TTS çalınamadı, tarayıcı robotik sesine düşülüyor:", err);
            isHodexSpeaking = false;
            speakTextRobotic(text, "jarvis");
        });
        return;
    }

    // 🤖 2. KLASİK ROBOTİK SES MOTORU
    speakTextRobotic(text, voiceMode);
}

function speakTextRobotic(text, voiceType) {
    if (!synth) return;
    if (synth.speaking) synth.cancel();

    const cleanStr = text.replace(/!\[.*?\]\(.*?\)/g, "").replace(/\[.*?\]/g, "").replace(/([#*_\-\|\{\}])/g, "").trim();
    if (!cleanStr) return;

    const utterThis = new SpeechSynthesisUtterance(cleanStr);
    utterThis.lang = 'tr-TR';
    utterThis.rate = 1.0;

    if (voiceType === "jarvis") {
        utterThis.pitch = 0.82;
    } else if (voiceType === "friday") {
        utterThis.pitch = 1.3;
    } else {
        utterThis.pitch = 1.0;
    }

    const voices = synth.getVoices();
    let chosenVoice = null;
    if (voiceType === "jarvis") {
        chosenVoice = voices.find(v => (v.lang.includes('tr') || v.lang.includes('TR')) && (v.name.includes('Tolga') || v.name.includes('Male') || v.name.includes('Erkek')));
    }

    if (!chosenVoice) {
        chosenVoice = voices.find(v => v.lang.includes('tr') || v.lang.includes('TR'));
    }

    if (chosenVoice) utterThis.voice = chosenVoice;

    isHodexSpeaking = true;
    utterThis.onend = () => { isHodexSpeaking = false; };
    utterThis.onerror = () => { isHodexSpeaking = false; };

    synth.speak(utterThis);
}

if (synth) {
    synth.onvoiceschanged = () => { synth.getVoices(); };
}

// --- SOHBET / KOMUT GÖNDERME ---
async function sendChatMessage() {
    const inputEl = document.getElementById("chat-input");
    const query = inputEl.value.trim();

    if (!query) return;

    // YAZIYLA MİKROFONU KAPATMA KONTROLÜ!
    if (query.toLowerCase().includes("mikrofonu kapat") || query.toLowerCase().includes("dinlemeyi durdur") || query.toLowerCase().includes("mikrofon kapat")) {
        appendMessage("KULLANICIMIZ", query, "user-msg");
        inputEl.value = "";
        appendMessage("HODEX AI", "Mikrofon sürekli dinleme modu başarıyla kapatıldı. Arayüzdeki butona tıklayarak dilediğiniz an açabilirsiniz.", "ai-msg");
        setContinuousMic(false);
        return;
    }

    appendMessage("KULLANICIMIZ", query, "user-msg");
    inputEl.value = "";

    const waitId = appendMessage("HODEX AI", "Sistem analiz ediliyor ve operasyon kararı alınıyor...", "ai-msg");

    try {
        const res = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query })
        });
        
        const data = await res.json();
        
        document.getElementById(waitId).querySelector(".msg-text").textContent = data.reply;
        
        // Sesli oku
        speakText(data.reply);

        if (data.executed_actions && data.executed_actions.length > 0) {
            playSound("sound-success");
            const trayEl = document.getElementById("actions-tray");
            data.executed_actions.forEach(actionText => {
                const pill = document.createElement("div");
                pill.className = "action-pill";
                pill.innerHTML = `<i class="fa-solid fa-circle-check"></i> ${actionText}`;
                trayEl.appendChild(pill);
            });
            loadMemories();
        }

    } catch (err) {
        console.error("Hata:", err);
        document.getElementById(waitId).querySelector(".msg-text").textContent = "Sunucu bağlantı hatası oluştu. Lütfen HODEX Core sunucusunun çalıştığından emin olun.";
    }
}

function sendQuickCommand(cmdText) {
    document.getElementById("chat-input").value = cmdText;
    sendChatMessage();
}

function appendMessage(author, text, msgClass) {
    const msgContainer = document.getElementById("chat-messages");
    const msgDiv = document.createElement("div");
    const uniqueId = "msg-" + Date.now();
    msgDiv.id = uniqueId;
    msgDiv.className = `msg ${msgClass}`;

    msgDiv.innerHTML = `
        <span class="msg-author">${author}:</span>
        <span class="msg-text">${text}</span>
    `;

    msgContainer.appendChild(msgDiv);
    msgContainer.scrollTop = msgContainer.scrollHeight;
    return uniqueId;
}

// --- MODAL İŞLEMLERİ ---
function openModal(modalId) {
    if (document.getElementById(modalId)) {
        document.getElementById(modalId).classList.add("active");
        playSound("sound-open");
    }
}

function showUpdateNotification() {
    openModal("modal-update");
    speakText("Yeni sistem güncellemesi geldi. En güncel sürüme resmi GitHub sayfamızdan erişebilirsiniz.");
}

function dismissUpdateBell() {
    if (document.getElementById("update-bell-container")) {
        document.getElementById("update-bell-container").classList.remove("has-update");
    }
    if (document.getElementById("modal-update")) {
        document.getElementById("modal-update").classList.remove("active");
    }
    speakText("Güncelleme bildirim rozeti gizlendi.");
}

function switchModalTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach(btn => btn.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(content => content.classList.remove("active"));
    
    event.currentTarget.classList.add("active");
    document.getElementById(tabId).classList.add("active");
}

// --- HAFIZA VE TAKVİM VERİ TABANI ---
async function loadMemories() {
    try {
        const res = await fetch("/api/memories");
        const data = await res.json();
        
        const memList = document.getElementById("memory-list");
        memList.innerHTML = "";
        data.memories.forEach(m => {
            const item = document.createElement("div");
            item.className = "list-item";
            item.innerHTML = `
                <div>
                    <strong><i class="fa-solid fa-key" style="color:var(--text-cyan);"></i> ${m.category}:</strong> ${m.content}
                    <div style="font-size:11px; color:var(--text-muted); margin-top:3px;">Kaydedilme: ${m.timestamp}</div>
                </div>
                <button class="hud-btn-danger" onclick="deleteMemoryRecord('${m.content}')"><i class="fa-solid fa-trash"></i></button>
            `;
            memList.appendChild(item);
        });

        const calList = document.getElementById("calendar-list");
        calList.innerHTML = "";
        data.calendar.forEach(c => {
            const item = document.createElement("div");
            item.className = "list-item";
            item.innerHTML = `
                <div>
                    <strong><i class="fa-solid fa-calendar-check" style="color:var(--highlight);"></i> ${c.date} | Saat: ${c.time}</strong>
                    <div style="margin-top:3px;">${c.description}</div>
                </div>
                <button class="hud-btn-danger" onclick="deleteMemoryRecord('${c.description}')"><i class="fa-solid fa-trash"></i></button>
            `;
            calList.appendChild(item);
        });
    } catch (err) {
        console.error("Hafıza yüklenemedi:", err);
    }
}

async function manuallyAddMemory() {
    const val = document.getElementById("mem-add-input").value.trim();
    if (!val) return;
    sendQuickCommand(`Bunu kalıcı hafızama kaydet: ${val}`);
    document.getElementById("mem-add-input").value = "";
    setTimeout(loadMemories, 2000);
}

async function manuallyAddCalendar() {
    const date = document.getElementById("cal-date").value;
    const time = document.getElementById("cal-time").value || "12:00";
    const desc = document.getElementById("cal-desc").value.trim();
    
    if (!date || !desc) {
        alert("Lütfen tarih ve etkinlik açıklaması girin.");
        return;
    }
    
    sendQuickCommand(`Takvime ekle: ${date} günü saat ${time} için "${desc}"`);
    document.getElementById("cal-desc").value = "";
    setTimeout(loadMemories, 2000);
}

async function deleteMemoryRecord(queryStr) {
    if (!confirm("Bu kaydı silmek istediğinize emin misiniz?")) return;
    try {
        const res = await fetch("/api/delete_memory", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: queryStr })
        });
        const data = await res.json();
        alert(data.message);
        loadMemories();
    } catch (err) {
        console.error("Silme hatası:", err);
    }
}

// --- AYARLAR ---
let currentSettings = {};

async function loadSettings() {
    try {
        const res = await fetch("/api/settings");
        currentSettings = await res.json();

        const userName = currentSettings.user_name || "Kullanıcı";
        const apiKey = currentSettings.gemini_api_key || "";

        document.getElementById("set-api-key").value = apiKey;
        document.getElementById("set-user-name").value = userName;
        document.getElementById("set-location").value = currentSettings.location || "Kayseri, Türkiye";
        
        const modelSelect = document.getElementById("set-model");
        if (currentSettings.selected_model) {
            modelSelect.value = currentSettings.selected_model;
        }

        const voiceSelect = document.getElementById("set-voice");
        if (currentSettings.voice_type) {
            voiceSelect.value = currentSettings.voice_type;
        }

        renderN8nHooks();

        // 🌟 İLK KEZ GİRİŞ YAPAN KULLANICILAR İÇİN OTOMATİK AYARLAR MODALI AÇMA
        if (!apiKey || apiKey === "GOOGLE_AI_STUDIO_API_KEY_BURAYA_GIRIN") {
            openModal("modal-settings");
            
            setTimeout(() => {
                speakText("HODEX Siber Asistana hoş geldiniz. Sistemin eksiksiz çalışması için lütfen zorunlu olan Google AI Studio API anahtarınızı ve isminizi giriniz.");
            }, 800);
            return;
        }

        // Normal giriş ise kişiselleştirilmiş karşılama cümlesini otomatik sesli söyle
        if (!window.hasSpokenWelcome) {
            window.hasSpokenWelcome = true;
            setTimeout(() => {
                speakText(`${userName} hoş geldin. Sana nasıl yardımcı olabilirim?`);
            }, 800);
        }
    } catch (err) {
        console.error("Ayarlar yüklenemedi:", err);
    }
}

function renderN8nHooks() {
    const list = document.getElementById("n8n-hooks-list");
    list.innerHTML = "";
    const hooks = currentSettings.n8n_webhooks || {};

    for (const [key, url] of Object.entries(hooks)) {
        const item = document.createElement("div");
        item.className = "list-item";
        item.innerHTML = `
            <div>
                <strong style="color:var(--highlight);">${key}:</strong> <span style="font-family:monospace; font-size:12px;">${url}</span>
            </div>
            <button class="hud-btn-danger" onclick="deleteN8nHook('${key}')"><i class="fa-solid fa-trash"></i></button>
        `;
        list.appendChild(item);
    }
}

function addN8nHook() {
    const key = document.getElementById("n8n-key").value.trim();
    const url = document.getElementById("n8n-url").value.trim();

    if (!key || !url) {
        alert("Lütfen bir otomasyon adı ve webhook URL girin.");
        return;
    }

    if (!currentSettings.n8n_webhooks) currentSettings.n8n_webhooks = {};
    currentSettings.n8n_webhooks[key] = url;
    
    document.getElementById("n8n-key").value = "";
    document.getElementById("n8n-url").value = "";
    renderN8nHooks();
}

function deleteN8nHook(key) {
    if (currentSettings.n8n_webhooks && currentSettings.n8n_webhooks[key]) {
        delete currentSettings.n8n_webhooks[key];
        renderN8nHooks();
    }
}

async function saveSettings() {
    currentSettings.gemini_api_key = document.getElementById("set-api-key").value;
    currentSettings.user_name = document.getElementById("set-user-name").value.trim() || "Kullanıcı";
    currentSettings.location = document.getElementById("set-location").value;
    currentSettings.selected_model = document.getElementById("set-model").value;
    currentSettings.voice_type = document.getElementById("set-voice").value;

    try {
        const res = await fetch("/api/settings", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(currentSettings)
        });
        const data = await res.json();
        alert(data.message);
        document.getElementById("modal-settings").classList.remove("active");

        // Kaydedilen yeni isme göre ekrandaki karşılama cümlesini anında güncelle ve sesli duyur!
        const newWelcome = `${currentSettings.user_name} hoş geldin. Sana nasıl yardımcı olabilirim?`;
        appendMessage("HODEX AI", `Sistem kimliği güncellendi: ${newWelcome}`, "ai-msg");
        speakText(`Teşekkürler ${currentSettings.user_name}. Yapılandırma ayarlarınız başarıyla kaydedildi.`);
    } catch (err) {
        console.error("Kaydetme hatası:", err);
    }
}

function playSound(audioId) {
    const soundEl = document.getElementById(audioId);
    if (soundEl) {
        soundEl.currentTime = 0;
        soundEl.play().catch(() => {});
    }
}
