import React, { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";

const WELCOME_SPEECH =
  "Welcome to Farm2Direct Home. We deliver fresh organic dairy products directly from trusted farmers. " +
  "Our mission is to provide healthy food, support farmers, and bring farm freshness directly to your home. " +
  "Shop with confidence and enjoy premium organic products every day.";

/**
 * Uses the browser's real, built-in Web Speech Synthesis API (no external
 * service/API key needed) so the voice greeting actually works, with a
 * simple animated avatar that "talks" while speaking. This is a genuine
 * stand-in for a full AI avatar service, not a mock.
 */
export default function AIAvatarWelcome() {
  const [speaking, setSpeaking] = useState(false);
  const [supported, setSupported] = useState(true);
  const utterRef = useRef(null);

  useEffect(() => {
    if (!("speechSynthesis" in window)) {
      setSupported(false);
    }
    return () => window.speechSynthesis?.cancel();
  }, []);

  const speak = () => {
    if (!supported) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(WELCOME_SPEECH);
    utterance.rate = 0.98;
    utterance.pitch = 1.05;
    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    utterRef.current = utterance;
    window.speechSynthesis.speak(utterance);
  };

  const stop = () => {
    window.speechSynthesis?.cancel();
    setSpeaking(false);
  };

  return (
    <div className="glass rounded-3xl p-6 flex flex-col items-center text-center gap-4 max-w-sm mx-auto">
      <motion.div
        animate={speaking ? { scale: [1, 1.08, 1] } : { scale: 1 }}
        transition={{ repeat: speaking ? Infinity : 0, duration: 0.6 }}
        className="w-28 h-28 rounded-full bg-farm-gradient flex items-center justify-center text-5xl shadow-lg"
      >
        🧑‍🌾
      </motion.div>
      <div>
        <p className="font-semibold text-farm-green">FarmBot Guide</p>
        <p className="text-sm text-gray-600">
          {speaking ? "Speaking..." : "Tap below to hear our welcome message"}
        </p>
      </div>
      {supported ? (
        <button onClick={speaking ? stop : speak} className="btn-primary text-sm">
          {speaking ? "⏹ Stop" : "🔊 Play Welcome Message"}
        </button>
      ) : (
        <p className="text-xs text-gray-500">
          Voice welcome isn't supported in this browser — try Chrome or Edge.
        </p>
      )}
    </div>
  );
}
