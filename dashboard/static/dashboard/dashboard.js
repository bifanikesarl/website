// Espace de gestion : menu mobile, confirmations, aperçu des images, filtres automatiques.
;(function () {
  "use strict"

  var sidebar = document.getElementById("dash-sidebar")
  var toggle = document.querySelector("[data-sidebar-toggle]")
  if (sidebar && toggle) {
    toggle.addEventListener("click", function (e) {
      e.stopPropagation()
      var open = sidebar.classList.toggle("is-open")
      toggle.setAttribute("aria-expanded", String(open))
    })
    document.addEventListener("click", function (e) {
      if (sidebar.classList.contains("is-open") && !sidebar.contains(e.target)) {
        sidebar.classList.remove("is-open")
        toggle.setAttribute("aria-expanded", "false")
      }
    })
  }

  // Confirmation avant une suppression
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.confirm(form.dataset.confirm)) e.preventDefault()
    })
  })

  // Aperçu immédiat de l'image choisie
  document.querySelectorAll("[data-image-input]").forEach(function (input) {
    input.addEventListener("change", function () {
      var box = input.closest(".image-input")
      if (!box || !input.files || !input.files[0]) return
      var file = input.files[0]
      var preview = box.querySelector("[data-preview]")
      var name = box.querySelector("[data-file-name]")
      if (name) name.textContent = file.name + " (" + Math.round(file.size / 1024) + " Ko)"
      if (preview && file.type.indexOf("image/") === 0) {
        var reader = new FileReader()
        reader.onload = function () {
          preview.classList.remove("is-empty")
          preview.innerHTML = ""
          var img = document.createElement("img")
          img.src = reader.result
          preview.appendChild(img)
        }
        reader.readAsDataURL(file)
      }
    })
  })

  // Listes déroulantes de filtre : envoi automatique
  document.querySelectorAll("[data-autosubmit]").forEach(function (select) {
    select.addEventListener("change", function () {
      select.form.submit()
    })
  })

  // Avertit si l'on quitte un formulaire modifié sans l'enregistrer
  document.querySelectorAll("form.edit-form").forEach(function (form) {
    var dirty = false
    form.addEventListener("input", function () { dirty = true })
    form.addEventListener("change", function () { dirty = true })
    form.addEventListener("submit", function () { dirty = false })
    window.addEventListener("beforeunload", function (e) {
      if (dirty) {
        e.preventDefault()
        e.returnValue = ""
      }
    })
  })
})()
