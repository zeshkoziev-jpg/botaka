const BOT_USERNAME = "eshqoziyevv_bot";
const WEB_LINK = `https://t.me/${BOT_USERNAME}?start=site`;
const APP_LINK = `tg://resolve?domain=${BOT_USERNAME}&start=site`;

document.getElementById("contactBtn").addEventListener("click", function (e) {
    e.preventDefault();

    // Avval Telegram ilovasini ochishga urinadi
    window.location.href = APP_LINK;

    // Ilova ochilmasa, 1 soniyadan keyin web havolaga o'tadi
    setTimeout(function () {
        if (!document.hidden) {
            window.location.href = WEB_LINK;
        }
    }, 1000);
});
