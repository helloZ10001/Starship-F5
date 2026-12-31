/* Only the explicit 2160p option uses this path. Everything is same-origin. */
window.openCinemaStream = function (video, url, startAt, onFallback) {
  let disposed = false;
  const fail = () => {
    if (!disposed) {
      disposed = true;
      queueMicrotask(onFallback);
    }
  };
  if (video.canPlayType('application/vnd.apple.mpegurl') && (!window.Hls || !Hls.isSupported() || /iP(ad|hone|od)/.test(navigator.userAgent))) {
    video.src = url;
    video.load();
    video.addEventListener('error', fail, {once: true});
    return {close() {disposed=true;video.removeEventListener('error',fail)},aim(){},starving(){}};
  }
  if (!window.Hls || !Hls.isSupported()) {
    queueMicrotask(onFallback);
    return {close(){disposed=true},aim(){},starving(){}};
  }
  const hls = new Hls({
    maxBufferLength: 15,
    backBufferLength: 12,
    maxBufferSize: 76 * 1024 * 1024,
    maxMaxBufferLength: 24,
    enableWorker: true,
    startPosition: Math.max(0, startAt || 0),
    startFragPrefetch: true
  });
  let recovered = false;
  hls.on(Hls.Events.ERROR, (_, event) => {
    if (disposed || !event.fatal) return;
    if (event.type===Hls.ErrorTypes.MEDIA_ERROR && !recovered) {
      recovered=true;
      hls.recoverMediaError();
    } else fail();
  });
  hls.loadSource(url);
  hls.attachMedia(video);
  return {hls:true,aim(){},starving(){},close(){disposed=true;hls.destroy()}};
};