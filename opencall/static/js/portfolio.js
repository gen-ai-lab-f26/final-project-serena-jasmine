// Show chosen file names on the upload page (the form works without this).
(function () {
  var input = document.querySelector('input[name="images"]');
  var list = document.querySelector('.file-list');
  if (!input || !list) return;
  input.addEventListener('change', function () {
    var names = Array.prototype.map.call(input.files, function (f) { return f.name; });
    list.textContent = names.length ? names.length + ' selected: ' + names.join(', ') : '';
  });
})();
