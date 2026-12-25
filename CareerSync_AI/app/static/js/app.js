document.addEventListener("DOMContentLoaded", function () {
  const fileInput = document.querySelector('input[type="file"]');
  if (fileInput) {
    fileInput.addEventListener("change", function () {
      const file = this.files && this.files[0];
      const note = document.querySelector(".dropzone p");
      if (file && note) note.textContent = "Selected: " + file.name;
    });
  }
});
