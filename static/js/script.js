(function () {
  const overlay = document.getElementById("loading-overlay");

  function showOverlay() {
    if (overlay) overlay.classList.remove("hidden");
  }
  function hideOverlay() {
    if (overlay) overlay.classList.add("hidden");
  }

  // Form submit olunca overlay göster
  function bindOverlayToForms() {
    document.querySelectorAll("form").forEach((form) => {
      form.addEventListener("submit", () => showOverlay());
    });
  }

  // AI cevabındaki Markdown bozukluklarını normalize et (###1 -> ### 1 vb.)
  function normalizeMarkdown(raw) {
    if (!raw) return raw;

    let text = raw;

    // 1) Başlıklarda ###1 gibi boşluksuz kullanım -> ### 1
    text = text.replace(/^(#{1,6})(\S)/gm, "$1 $2");

    // 2) Başlıklardan önce mutlaka boş satır (parser daha iyi ayırıyor)
    text = text.replace(/([^\n])\n(#{1,6}\s)/g, "$1\n\n$2");

    // 3) Liste maddeleri paragraf içinde akmasın (öncesine boş satır koy)
    //    "* madde" / "- madde" / "1. madde"
    text = text.replace(/([^\n])\n(\s*(?:\* |- |\d+\.)\s+)/g, "$1\n\n$2");

    // 4) Kod bloklarından önce/sonra boş satır (``` daha stabil)
    text = text.replace(/([^\n])\n```/g, "$1\n\n```");
    text = text.replace(/```\n([^\n])/g, "```\n\n$1");

    return text;
  }

  function renderMarkdown() {
    const blocks = document.querySelectorAll(".explanation-text");
    blocks.forEach((div) => {
      // innerText: HTML entity / güvenlik için en stabil okuma
      const rawText = div.innerText;

      const fixed = normalizeMarkdown(rawText);

      // breaks:true => tek satır sonlarını daha okunur yapar
      const html = marked.parse(fixed, { breaks: true });

      div.innerHTML = html;
    });
  }

  // Sayfa yüklendi
  document.addEventListener("DOMContentLoaded", () => {
    bindOverlayToForms();
    renderMarkdown();

    // Eğer sayfa geri gelince overlay açık kalırsa kapat
    hideOverlay();
  });
})();