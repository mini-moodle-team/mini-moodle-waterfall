// 共用確認對話框（EIR-12.1、EIR-12.2）：送出有 data-confirm 的表單前，先顯示該表單的說明文字。
(function () {
  const dialog = document.getElementById("confirm-dialog");
  const message = document.getElementById("confirm-dialog-message");
  const okButton = document.getElementById("confirm-dialog-ok");
  const cancelButton = document.getElementById("confirm-dialog-cancel");

  let pendingForm = null; // 等待確認的表單
  let pendingButton = null; // 使用者按下的送出按鈕
  let confirmed = false; // 只有按「確認」後的那一次送出為 true

  document.addEventListener("submit", function (event) {
    const form = event.target;
    if (!form.hasAttribute("data-confirm") || confirmed) {
      return;
    }
    event.preventDefault();
    pendingForm = form;
    pendingButton = event.submitter;
    message.textContent = form.getAttribute("data-confirm");
    dialog.showModal();
  });

  okButton.addEventListener("click", function () {
    dialog.close();
    // requestSubmit() 會再觸發一次 submit 事件，並保留送出按鈕的 name 與 value
    confirmed = true;
    pendingForm.requestSubmit(pendingButton);
    // 立即重設，之後再送出時仍會顯示對話框
    confirmed = false;
  });

  // 按 Esc 時，瀏覽器會自行關閉 <dialog>，同樣不送出
  cancelButton.addEventListener("click", function () {
    dialog.close();
  });
})();
