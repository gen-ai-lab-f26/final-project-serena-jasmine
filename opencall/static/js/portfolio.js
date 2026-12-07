// Upload page helpers. The form still works without this script: in
// "Write it myself" mode the server never reads uploaded images.
(function () {
  // Show chosen file names.
  var input = document.querySelector('input[name="images"]');
  var list = document.querySelector('.file-list');
  if (input && list) {
    input.addEventListener('change', function () {
      var names = Array.prototype.map.call(input.files, function (f) { return f.name; });
      list.textContent = names.length ? names.length + ' selected: ' + names.join(', ') : '';
    });
  }

  // "Write it myself" hides the image upload and the consent for sending
  // images, since nothing is uploaded. Section numbers are renumbered so
  // they stay 01, 02, 03 with no gap. (Added Dec 7, 2026, Jasmine.)
  var radios = document.querySelectorAll('input[name="mode"]');
  var aiOnly = document.querySelectorAll('.form-section.ai-only');
  if (!radios.length || !aiOnly.length) return;

  function update() {
    var manual = document.querySelector('input[name="mode"][value="manual"]:checked') !== null;
    Array.prototype.forEach.call(aiOnly, function (section) {
      section.hidden = manual;
      section.disabled = manual;  // its fields aren't sent while hidden
    });
    if (manual && input) {
      input.value = '';
      if (list) list.textContent = '';
    }
    var n = 0;
    Array.prototype.forEach.call(document.querySelectorAll('.form-section'), function (section) {
      if (section.hidden) return;
      n += 1;
      var num = section.querySelector('legend .n');
      if (num) num.textContent = (n < 10 ? '0' : '') + n;
    });
  }

  Array.prototype.forEach.call(radios, function (r) { r.addEventListener('change', update); });
  update();
})();
