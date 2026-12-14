/* Contact form and copy-address button. No dependencies. */
(function () {
  "use strict";
  var form = document.getElementById("contact-form");
  var loaded = Date.now();

  function setStatus(node, text, state) {
    if (!node) return;
    node.textContent = text;
    if (state) node.setAttribute("data-state", state); else node.removeAttribute("data-state");
  }

  if (form) {
    var status = form.querySelector(".form-status");
    var button = form.querySelector("button[type=submit]");
    var label = button.textContent;

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      if (!form.reportValidity()) return;
      var fields = form.elements;
      var payload = {
        name: fields.name.value,
        email: fields.email.value,
        topic: fields.topic.value,
        message: fields.message.value,
        website: fields.website.value,
        elapsed: Math.round((Date.now() - loaded) / 1000)
      };
      button.disabled = true;
      button.textContent = "Sending";
      setStatus(status, "", null);

      // text/plain keeps this a "simple" request, which the relay accepts without a preflight.
      fetch(form.getAttribute("data-endpoint"), {
        method: "POST",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify(payload)
      })
        .then(function (response) { return response.json(); })
        .then(function (result) {
          if (!result.ok) throw new Error(result.error || "failed");
          form.reset();
          loaded = Date.now();
          setStatus(status, "Thank you. Your message is on its way, and we will reply by email.", "ok");
        })
        .catch(function (error) {
          var text = error && error.message === "invalid"
            ? "Please check your name, email address and message, then try again."
            : "The message could not be sent. Please email us at the address below.";
          setStatus(status, text, "error");
        })
        .then(function () {
          button.disabled = false;
          button.textContent = label;
        });
    });
  }

  var copy = document.querySelector("[data-copy]");
  if (copy) {
    var copied = document.querySelector(".copied");
    var timer = 0;
    var done = function (ok) {
      setStatus(copied, ok ? "Copied" : "Press Ctrl+C to copy", null);
      clearTimeout(timer);
      timer = setTimeout(function () { setStatus(copied, "", null); }, 2600);
    };
    var legacy = function () {
      var address = document.getElementById("address");
      var range = document.createRange();
      range.selectNodeContents(address);
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      try { return document.execCommand("copy"); } catch (error) { return false; }
    };
    copy.addEventListener("click", function () {
      var text = copy.getAttribute("data-copy");
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(legacy()); });
      } else {
        done(legacy());
      }
    });
  }
})();
