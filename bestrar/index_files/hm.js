// Compatibility path for published BestRAR pages.
(function () {
  var script = document.createElement('script');
  script.src = new URL('../../assets/analytics.js', document.currentScript.src).href;
  script.async = true;
  document.head.appendChild(script);
})();
