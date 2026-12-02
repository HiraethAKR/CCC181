const addForm = document.getElementById("add-form");
if (addForm) {
  addForm.addEventListener("submit", () => {
    const button = addForm.querySelector("button[type=submit]");
    if (button) {
      button.disabled = true;
      button.textContent = "Saving trial…";
    }
  });
}