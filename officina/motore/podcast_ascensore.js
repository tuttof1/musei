const podcast = { audio: null, rotto: false };
fetch(PODCAST, { method: 'HEAD' }).then(r => { if (r.ok) $('btnPodcast').hidden = false; }).catch(() => { });
$('btnPodcast').onclick = () => {
  if (!podcast.audio) {
    podcast.audio = new Audio(); podcast.audio.preload = 'auto'; podcast.audio.volume = 0.55;
    podcast.audio.addEventListener('error', () => { podcast.rotto = true; $('btnPodcast').classList.remove('attivo'); sugg('Il podcast non si riesce a caricare', 3500); });
    podcast.audio.src = PODCAST;
  }
  if (podcast.audio.paused) { const p = podcast.audio.play(); if (p && p.catch) p.catch(() => { }); $('btnPodcast').classList.add('attivo'); sugg('Podcast della squadra · tocca di nuovo per la pausa', 3000); }
  else { podcast.audio.pause(); $('btnPodcast').classList.remove('attivo'); }
};
$('btnAscensore').onclick = () => {
  $('velo').classList.add('vis');
  setTimeout(() => { inCabina(); setTimeout(() => $('velo').classList.remove('vis'), 80); }, 480);
};
