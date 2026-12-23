// Inline SVG, rendered locally in the side panel.
const STUDIO_ICONS={
history:'<path d="M3.2 11A9 9 0 1 1 5 17M3 5.5V11h5.5M12 7.5V12l3.2 2"/>',
settings:'<path d="M10 2h4l.7 2.3 2.1.9 2.1-1.1 2.9 2.8-1.2 2.2.9 2.1 2.2.7v3.8l-2.3.8-.9 2 1.2 2.1-2.8 2.9-2.2-1.2-2.1.9-.7 2.3H10l-.8-2.3-2.1-.9L5 23.5l-2.8-2.8 1.1-2.2-.8-2.1-2.3-.7v-3.8l2.3-.7.9-2.1-1.2-2.2L5 4.1l2.2 1.1 2.1-.9Z" transform="translate(2.05 .55) scale(.83)" stroke-width="2.1"/><circle cx="12" cy="12" r="3.3"/>',
upload:'<path d="M12 15V3M7 8l5-5 5 5M4 14v5a2 2 0 002 2h12a2 2 0 002-2v-5"/>',
download:'<path d="M12 3v12M7 10l5 5 5-5M4 15v4a2 2 0 002 2h12a2 2 0 002-2v-4"/>',
check:'<path d="m5 12 4.5 4.5L19 7"/>',
wait:'<circle cx="12" cy="12" r="9.2"/><path d="M12 7.5v4.8l3 1.8"/>',
prev:'<path d="m15 5-7 7 7 7"/>',next:'<path d="m9 5 7 7-7 7"/>',
play:'<path d="M5 4Q5 1 8 2.7l13 8q2 1.3 0 2.6l-13 8Q5 23 5 20Z" fill="currentColor" stroke="none"/>',
pause:'<path d="M8 5v14m8-14v14" stroke-width="5"/>',
expand:'<path d="M3 9V4a1 1 0 011-1h5m6 0h5a1 1 0 011 1v5m0 6v5a1 1 0 01-1 1h-5m-6 0H4a1 1 0 01-1-1v-5" stroke-width="2.25"/>',
renew:'<path d="M3 11a9 9 0 1 1 2.1 7M3 4.8V11h6.2"/>',
columns:'<rect x="2.5" y="4" width="7.4" height="16" rx="1.5"/><rect x="14.1" y="4" width="7.4" height="16" rx="1.5"/>',
close:'<path d="M6 6l12 12m0-12L6 18"/>',
bars:'<path d="M3 10v4m4.5-8v12M12 3v18m4.5-13v8M21 10v4" stroke-width="2.5"/>'
};
Object.assign(STUDIO_ICONS,{
 moon:'<path d="M20.6 14.5A9.2 9.2 0 0 1 9.5 3.4a9 9 0 1 0 11.1 11.1Z"/>',
 sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
 more:'<path d="M5 12h.1m6.9 0h.1m6.9 0h.1" stroke-width="3.5"/>',
 movie:'<rect x="2.5" y="4" width="19" height="16" rx="3"/><path d="m10 9 5 3-5 3z"/>',
 down:'<path d="m6 9 6 6 6-6"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.2"/>',
 error:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5m0 4v.2"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 list:'<path d="M9 5h12M9 12h12M9 19h12M3 5h1M3 12h1M3 19h1"/>'
});
Object.assign(STUDIO_ICONS,{
  "folder": "<path d=\"M2.5 6a2 2 0 012-2H10l2.5 3h7a2 2 0 012 2v9a2 2 0 01-2 2h-15a2 2 0 01-2-2z\"/>",
  "pictures": "<rect x=\"3\" y=\"3\" width=\"18\" height=\"18\" rx=\"3\"/><circle cx=\"9\" cy=\"9\" r=\"2\"/><path d=\"m4 18 5-5 3.5 3.5 4.5-6 4 5\"/>",
  "search": "<circle cx=\"10.5\" cy=\"10.5\" r=\"7\"/><path d=\"m16 16 5 5\"/>",
  "fast": "<path d=\"M13 2 4 14h7l-1 8 10-12h-8z\"/>",
  "tools": "<path d=\"M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11\"/><circle cx=\"10\" cy=\"6\" r=\"2\"/><circle cx=\"16\" cy=\"12\" r=\"2\"/><circle cx=\"8\" cy=\"18\" r=\"2\"/>",
  "archive": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"5\" rx=\"1.5\"/><path d=\"M5 9v9a2 2 0 0 0 2 2h10a2 2 0 002-2V9m-11 4h6\"/>",
  "skip": "<path d=\"m5 5 10 7-10 7zM19 5v14\"/>",
  "focus": "<path d=\"M8 4H5a1 1 0 00-1 1v3m12-4h3a1 1 0 011 1v3M4 16v3q0 1 1 1h3m12-4v3q0 1-1 1h-3\"/><circle cx=\"12\" cy=\"12\" r=\"4\"/>",
  "backdrop": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"13\" rx=\"2\"/><path d=\"M7 21h10m-5-4v4\"/>"
});
function studioIcon(name) {
  return '<svg aria-hidden="true" viewBox="0 0 24 24">'+STUDIO_ICONS[name]+'</svg>';
}
document.querySelectorAll('[data-ico]').forEach(el=>el.insertAdjacentHTML('afterbegin',studioIcon(el.dataset.ico)));
