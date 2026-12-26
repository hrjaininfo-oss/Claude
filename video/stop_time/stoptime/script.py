# -*- coding: utf-8 -*-
"""Screenplay data: shot timing, dialogue, voices. Single source of truth for picture, sound and subtitles."""
FPS = 24
DURATION = 120.0
TITLE = "THE BOY WHO COULD STOP TIME"

# id, start, end, description
SHOTS = [
    ("s01", 0.0, 5.2, "Golden-hour street, Aarav walks to the watch shop"), ("s02", 5.2, 9.0, "Shop interior, light shafts"),
    ("s03", 9.0, 11.8, "Macro: the golden watch, focus pull"), ("s04", 11.8, 15.0, "Aarav's face lit by gold"),
    ("s05", 15.0, 18.6, "He lifts the watch, particles swirl"), ("s06", 18.6, 22.0, "Watch macro, energy rings"),
    ("s07", 22.0, 26.2, "Shockwave freezes the city"), ("s08", 26.2, 30.0, "Aarav steps out, stunned"),
    ("s09", 30.0, 35.0, "Dolly through the frozen street"), ("s10", 35.0, 40.0, "Macro: suspended water"),
    ("s11", 40.0, 45.0, "Frozen birds, low angle"), ("s12", 45.0, 50.5, "Tracking: walking through frozen time"),
    ("s13", 50.5, 55.0, "He touches a hanging droplet"), ("s14", 55.0, 60.0, "Low-angle hero shot"),
    ("s15", 60.0, 63.5, "Time slips: his sister chases her ball"), ("s16", 63.5, 67.0, "Aarav notices"),
    ("s17", 67.0, 70.0, "The truck bears down"), ("s18", 70.0, 72.0, "The girl looks up"),
    ("s19", 72.0, 75.0, "He stops time again"), ("s20", 75.0, 79.5, "Frozen an arm's length away"),
    ("s21", 79.5, 85.5, "ONE CHANCE LEFT"), ("s22", 85.5, 90.0, "The decision"),
    ("s23", 90.0, 95.0, "Slow-motion run"), ("s24", 95.0, 99.5, "All the remaining power"),
    ("s25", 99.5, 105.0, "He pulls her clear"), ("s26", 105.0, 108.5, "Time resumes"),
    ("s27", 108.5, 112.0, "Family reunited"), ("s28", 112.0, 116.0, "The watch is gone"), ("s29", 116.0, 120.0, "Sunset crane")]

# id, start, speaker, Hindi, English
LINES = [
    ("d1", 12.15, "aarav", "अरे वाह! ये घड़ी, कितनी सुंदर है!", "Wow! This watch... it's so beautiful!"),
    ("d2", 26.9, "aarav", "ये क्या? सब कुछ, रुक गया!", "What? Everything... has stopped!"),
    ("d3", 46.2, "aarav", "पूरी दुनिया थम गई। सिर्फ़ मैं चल सकता हूँ!", "The whole world is still. Only I can move!"),
    ("d4", 56.6, "aarav", "मैं समय को रोक सकता हूँ!", "I can stop time!"),
    ("d5", 64.9, "aarav", "गुड़िया! वहाँ मत जाओ!", "Gudiya! Don't go there!"),
    ("d6", 72.5, "aarav", "नहीं! रुक जाओ!", "No! Stop!"),
    ("d7", 81.4, "watch", "सिर्फ़ एक मौका बाकी है।", "Only one chance is left."),
    ("d8", 86.1, "aarav", "एक आख़िरी मौका। मेरी बहन के लिए।", "One last chance. For my sister."),
    ("d9", 108.9, "sister", "भैया! आपने मुझे बचा लिया!", "Brother! You saved me!"),
    ("d10", 112.5, "aarav_vo", "असली ताकत दुनिया को रोकने में नहीं, किसी की ज़िंदगी बचाने में है।", "True power is not in stopping the world, but in saving someone's life."),
]
# Kokoro voice, speed, pitch shift (semitones), max seconds
VOICES = {"aarav": ("hf_beta", .90, -1.0), "aarav_vo": ("hf_beta", .82, -1.0), "sister": ("hf_alpha", 1.0, 3.0), "watch": ("hm_omega", .74, -4.0)}
