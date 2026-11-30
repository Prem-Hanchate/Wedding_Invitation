(() => {
  const form = document.querySelector("[data-wishes-form]");
  const list = document.getElementById("wishesList");
  const status = document.querySelector("[data-wishes-status]");
  if (!form || !list || !status) return;
  const key = "wedding-guest-wishes";
  const read = () => { try { return JSON.parse(localStorage.getItem(key) || "[]").slice(0, 12); } catch { return []; } };
  const render = () => { list.replaceChildren(...read().map((wish) => { const article = document.createElement("article"); article.className = "wish-item"; article.innerHTML = "<strong></strong><p></p>"; article.querySelector("strong").textContent = wish.name; article.querySelector("p").textContent = wish.message; return article; })); };
  render();
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const wish = {
      name: String(data.get("entry.877086558")).trim(),
      message: String(data.get("entry.1498135098")).trim(),
      createdAt: Date.now()
    };
    const submit = form.querySelector("[type=submit]"); submit.disabled = true; status.textContent = "Sending your wish...";
    try {
      const googleFormData = new FormData();
      googleFormData.append("entry.877086558", wish.name);
      googleFormData.append("entry.1498135098", wish.message);
      await fetch(form.action, { method: "POST", mode: "no-cors", body: googleFormData });
      localStorage.setItem(key, JSON.stringify([wish, ...read()].slice(0, 12)));
      form.reset();
      form.hidden = true;
      render();
      status.textContent = "Your wish has been added.";
      status.className = "form-status success";
    }
    catch { status.textContent = "We couldn't send that yet. Please try again."; status.className = "form-status error"; }
    finally { submit.disabled = false; }
  });
})();
