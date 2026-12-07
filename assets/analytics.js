// BestRAR keeps its existing analytics; WordTree and the directory do not load it.
var _hmt = window._hmt || [];
(function () {
  if (document.querySelector('script[data-bestrar-analytics]')) return;
  var script = document.createElement('script');
  script.src = 'https://hm.baidu.com/hm.js?7ad2979dad8c0eabc0d73a9992edabfe';
  script.async = true;
  script.setAttribute('data-bestrar-analytics', '');
  document.head.appendChild(script);
})();
