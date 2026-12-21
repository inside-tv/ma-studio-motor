# Narrate one line with a Microsoft neural voice (edge-tts, free) and keep the time of every word for the captions.
# Writes <out>.mp3 and <out>.words.json ([{"text", "start", "end"}] in seconds).
# usage: python3 voz.py es <out_base> "<text>" [voice]
import asyncio, json, re, sys
import edge_tts

VOICES = {"es": "es-EC-AndreaNeural"}  # Ecuadorian female voice: the salon is in Ecuador
RATE = {"es": "+5%"}  # a touch faster than default: shorts reward pace

# brand name: «MA Studio» is said «eme a estudio». The voice gets «Emeá Estudio» and says it 20 % slower than the rest so it
# is heard clearly (Arturo chose this take, «lenta1», 2026-12-21); captions still show «MA Studio».
BRAND = re.compile(r"\bM\s*(?:&|y)?\s*A(?:\s+(?:Hair\s+)?Studio)?\b")
BRAND_SAY, BRAND_RATE = "Emeá Estudio", "-20%"
# edge-tts sends 24 kHz 48 kbit/s mono MP3: 144-byte frames of 24 ms, so pieces can be cut and joined at frame boundaries
FRAME_B, FRAME_S = 144, 0.024

def spoken(text):
    return BRAND.sub(lambda m: BRAND_SAY if "studio" in m.group(0).lower() else "Emeá", text)

def pieces(text):
    out, k = [], 0
    for m in BRAND.finditer(text):
        if text[k:m.start()].strip(): out.append((text[k:m.start()], False))
        out.append((BRAND_SAY if "studio" in m.group(0).lower() else "Emeá", True)); k = m.end()
    tail = text[k:]
    if tail.strip():
        if out and re.fullmatch(r"[\s.,;:!?¡¿…]+", tail): out[-1] = (out[-1][0] + tail.strip(), out[-1][1])
        else: out.append((tail, False))
    return out

def shown(words):
    out = []
    for w in words:  # put the written brand back in the captions
        t = w["text"]
        if t.lower().startswith("emeá"): w = {**w, "text": "MA" + t[4:]}
        elif t.lower().startswith("estudio") and out and out[-1]["text"].startswith("MA"): w = {**w, "text": "Studio" + t[7:]}
        out.append(w)
    return out

async def say(text, voice, rate):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in com.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7; words.append({"text": ch["text"], "start": s, "end": s + ch["duration"] / 1e7})
    return bytes(audio), words

async def main(lang, out, text, voice=None):
    voice = voice or VOICES[lang]; parts = pieces(text)
    audio, words, t = bytearray(), [], 0.0
    for i, (chunk, slow) in enumerate(parts):
        a, w = await say(chunk, voice, BRAND_RATE if slow else RATE[lang])
        if not w: sys.exit(f"edge-tts no devolvió tiempos de palabra para: {chunk[:60]}")
        # trim the silence around the joins: keep 50 ms before the first word and 80 ms after the last one
        f0 = max(0, int((w[0]["start"] - 0.05) / FRAME_S)) if i else 0
        f1 = min(len(a) // FRAME_B, int((w[-1]["end"] + 0.08) / FRAME_S) + 1) if i < len(parts) - 1 else len(a) // FRAME_B
        audio += a[f0 * FRAME_B:f1 * FRAME_B]
        words += [{**x, "start": t + x["start"] - f0 * FRAME_S, "end": t + x["end"] - f0 * FRAME_S} for x in w]
        t += (f1 - f0) * FRAME_S
    open(out + ".mp3", "wb").write(audio)
    json.dump(shown(words), open(out + ".words.json", "w"), ensure_ascii=False)

if __name__ == "__main__":
    for attempt in range(3):  # the service drops a connection now and then
        try: asyncio.run(main(*sys.argv[1:5])); break
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == 2: raise
