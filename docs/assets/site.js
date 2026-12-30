(function () {
  'use strict';

  document.addEventListener('click', function (event) {
    var button = event.target.closest('.copy');
    if (!button) return;
    var text = button.parentNode.querySelector('pre').textContent;
    var done = function (label) {
      button.textContent = label;
      setTimeout(function () { button.textContent = 'कॉपी करें'; }, 2000);
    };
    var fallback = function () {
      var range = document.createRange();
      range.selectNodeContents(button.parentNode.querySelector('pre'));
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      done(document.execCommand('copy') ? 'कॉपी हो गया' : 'चुना हुआ है, Ctrl+C दबाइए');
    };
    if (!navigator.clipboard) { fallback(); return; }
    navigator.clipboard.writeText(text).then(function () { done('कॉपी हो गया'); }, fallback);
  });

  var box = document.getElementById('q');
  if (!box) return;
  var chips = Array.from(document.querySelectorAll('.chip'));
  var groups = Array.from(document.querySelectorAll('.group'));
  var count = document.getElementById('count');
  var theme = '';

  function filter() {
    var words = box.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var total = 0;
    groups.forEach(function (group) {
      var shown = 0;
      group.querySelectorAll('li').forEach(function (item) {
        var text = (item.textContent + ' ' + item.dataset.k).toLowerCase();
        var match = (!theme || item.dataset.t === theme) && words.every(function (w) { return text.includes(w); });
        item.hidden = !match;
        if (match) shown += 1;
      });
      group.hidden = shown === 0;
      total += shown;
    });
    count.textContent = !words.length && !theme ? '' : (total ? total + ' विषय मिले' : 'कुछ नहीं मिला। कोई छोटा शब्द लिखिए, जैसे डर या काम।');
  }

  box.addEventListener('input', filter);
  box.form.addEventListener('submit', function (event) {
    event.preventDefault();
    document.getElementById('topics').scrollIntoView();
  });
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      theme = chip.dataset.f;
      chips.forEach(function (other) { other.setAttribute('aria-pressed', String(other === chip)); });
      filter();
    });
  });
}());
