export function connectEventStream({ onOpen, onError, onMessage }) {
  const es = new EventSource('/events');

  es.onopen = onOpen;
  es.onerror = onError;
  es.onmessage = (e) => {
    let ev;
    try {
      ev = JSON.parse(e.data);
    } catch {
      return;
    }
    onMessage(ev);
  };

  return es;
}