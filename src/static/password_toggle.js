// 切換顯示／隱藏密碼（EIR-1.2、EIR-2.1）：註冊頁與登入頁共用。
// 按鈕的 data-toggle-password 為要切換的密碼欄位 id。
(function () {
  document.querySelectorAll("[data-toggle-password]").forEach(function (button) {
    const input = document.getElementById(button.dataset.togglePassword);
    button.addEventListener("click", function () {
      const hidden = input.type === "password";
      input.type = hidden ? "text" : "password";
      button.textContent = hidden ? "隱藏" : "顯示";
    });
  });
})();
