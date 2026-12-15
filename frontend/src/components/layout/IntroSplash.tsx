import React, { useEffect, useRef, useState } from 'react';
import { ArrowRight, Volume2, VolumeX } from 'lucide-react';

interface IntroSplashProps {
  onStartReveal: () => void;
  onComplete: () => void;
}

const INTRO_CUTOFF_SECONDS = 2.45; // Stop during the cyan/amber tunnel before the generic mockup UI appears (~2.8s)
const TRANSITION_DURATION_MS = 650;

export const IntroSplash: React.FC<IntroSplashProps> = ({ onStartReveal, onComplete }) => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const finishedRef = useRef(false);
  const [fadingOut, setFadingOut] = useState(false);
  const [isMuted, setIsMuted] = useState(true);

  const finishIntro = (immediateStop = false) => {
    if (finishedRef.current) return;
    finishedRef.current = true;
    if (immediateStop && audioRef.current) {
      audioRef.current.pause();
    }
    setFadingOut(true);
    onStartReveal();
    window.setTimeout(() => {
      if (audioRef.current) {
        audioRef.current.pause();
      }
      onComplete();
    }, TRANSITION_DURATION_MS);
  };

  useEffect(() => {
    const video = videoRef.current;
    const audio = audioRef.current;
    if (video) {
      video.play().catch(() => {
        // Fallback timer handles environments where autoplay is blocked
      });
    }
    if (audio) {
      audio.volume = 0.75;
      audio
        .play()
        .then(() => {
          setIsMuted(false);
        })
        .catch(() => {
          // Browser blocked unmuted autoplay prior to user gesture
          setIsMuted(true);
        });
    }
    const safetyTimer = window.setTimeout(() => {
      finishIntro(false);
    }, 3500);
    return () => {
      window.clearTimeout(safetyTimer);
      if (audio) audio.pause();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleTimeUpdate = () => {
    const video = videoRef.current;
    if (video && video.currentTime >= INTRO_CUTOFF_SECONDS) {
      finishIntro(false);
    }
  };

  const toggleMute = () => {
    const audio = audioRef.current;
    const video = videoRef.current;
    if (!audio) return;
    if (isMuted) {
      audio.muted = false;
      audio.volume = 0.75;
      if (video && Math.abs(audio.currentTime - video.currentTime) > 0.15) {
        audio.currentTime = video.currentTime;
      }
      audio.play().catch(() => {});
      setIsMuted(false);
    } else {
      audio.muted = true;
      setIsMuted(true);
    }
  };

  return (
    <div
      onClick={() => {
        if (isMuted) toggleMute();
      }}
      className={`fixed inset-0 z-[100] bg-[#07090B] overflow-hidden select-none transition-all duration-600 ease-out ${
        fadingOut ? 'opacity-0 scale-110 pointer-events-none' : 'opacity-100 scale-100'
      }`}
    >
      <audio ref={audioRef} src="/mmx-intro-audio.wav" preload="auto" />

      <video
        ref={videoRef}
        src="/mmx-intro.mp4"
        autoPlay
        muted
        playsInline
        preload="auto"
        onTimeUpdate={handleTimeUpdate}
        onEnded={() => finishIntro(false)}
        onError={() => finishIntro(true)}
        className="w-full h-full object-cover"
      />

      {/* Subtle Bottom-Right Controls */}
      <div className="fixed bottom-6 right-6 flex items-center gap-2.5 z-[101]">
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            toggleMute();
          }}
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md bg-black/60 border border-white/15 hover:border-white/35 text-slate-200 font-mono text-xs uppercase tracking-wider backdrop-blur-sm transition-colors cursor-pointer"
          aria-label={isMuted ? 'Unmute intro music' : 'Mute intro music'}
        >
          {isMuted ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5 text-[#C6F432]" />}
          <span>{isMuted ? 'Sound Off' : 'Sound On'}</span>
        </button>

        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            finishIntro(true);
          }}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase tracking-wider transition-colors cursor-pointer"
        >
          <span>Skip Intro</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
};
