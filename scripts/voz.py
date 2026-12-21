# Narrate one line with a Microsoft neural voice (edge-tts, free) and keep the time of every word for the captions.
# Writes <out>.mp3 and <out>.words.json ([{"text", "start", "end"}] in seconds).
# usage: python3 voz.py es <out_base> "<text>" [voice]
import asyncio, json, re, sys
import edge_tts

VOICES = {"es": "es-EC-AndreaNeural"}  # Ecuadorian female voice: the salon is in Ecuador
RATE = {"es": "+5%"}  # a touch faster than default: shorts reward pace

# brand name: «MA Studio» is said «Emeá Estudio» (Arturo chose this reading, 2026-12-20); captions still show «MA Studio»
SAY = [(re.compile(r"\bM\s*(?:&|y)?\s*A\s+(?:Hair\s+)?Studio\b"), "Emeá Estudio"), (re.compile(r"\bMA\b"), "Emeá")]

def spoken(text):
    for rx, rep in SAY: text = rx.sub(rep, text)
    return text

def shown(words):
    out = []
    for w in words:  # put the written brand back in the captions
        t = w["text"]
        if t.lower().startswith("emeá"): w = {**w, "text": "MA" + t[4:]}
        elif t.lower().startswith("estudio") and out and out[-1]["text"].startswith("MA"): w = {**w, "text": "Studio" + t[7:]}
        out.append(w)
    return out

async def main(lang, out, text, voice=None):
    com = edge_tts.Communicate(spoken(text), voice or VOICES[lang], rate=RATE[lang], boundary="WordBoundary")
    words = []
    with open(out + ".mp3", "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; words.append({"text": ch["text"], "start": s, "end": s + ch["duration"] / 1e7})
    if not words: sys.exit(f"edge-tts no devolvió tiempos de palabra para: {text[:60]}")
    json.dump(shown(words), open(out + ".words.json", "w"), ensure_ascii=False)

if __name__ == "__main__":
    for attempt in range(3):  # the service drops a connection now and then
        try: asyncio.run(main(*sys.argv[1:5])); break
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == 2: raise
