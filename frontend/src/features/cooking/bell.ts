export interface Bell {
  prepare: () => void;
  ring: () => void;
  close: () => void;
}

const NOTES = [0, 0.25, 0.5, 1.2, 1.45, 1.7];

/** A short bell made by the browser, without a sound file. Silent where sound is refused. */
export function createBell(): Bell {
  let audio: AudioContext | undefined;
  return {
    prepare() {
      if (!('AudioContext' in window)) return;
      audio ??= new AudioContext();
      // Refused sound is not a failure: the message on the screen remains.
      audio.resume().catch(() => undefined);
    },
    ring() {
      if (!audio) return;
      for (const delay of NOTES) {
        const start = audio.currentTime + delay;
        const note = audio.createOscillator();
        const volume = audio.createGain();
        note.frequency.value = 880;
        volume.gain.setValueAtTime(0.4, start);
        volume.gain.exponentialRampToValueAtTime(0.001, start + 0.22);
        note.connect(volume).connect(audio.destination);
        note.start(start);
        note.stop(start + 0.22);
      }
    },
    close() {
      audio?.close().catch(() => undefined);
      audio = undefined;
    },
  };
}
