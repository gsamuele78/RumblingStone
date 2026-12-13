"""R-169: giudice d'impaginazione su Kaggle T4, prova a verità nota.

Qwen3-VL-8B-Instruct (Apache 2.0, scheda verificata il 2026-12-09, revisione
0c351dd0) a 4 bit (bitsandbytes nf4, calcolo in fp16: la T4 non ha bf16).
Le coppie arrivano da un dataset privato montato in /kaggle/input: per ogni
coppia NN due immagini, NN-1.png e NN-2.png, prodotte da
`scripts/varianti_stampa.py --prova` con le immagini coperte da un rettangolo
grigio. La chiave (quale delle due è peggiorata) NON sale su Kaggle: il
giudice non la vede, il conto si fa in locale con `misura_vlm.py`.

Configurazioni, come nel giudice della prosa di R-168:
- diretto: probabilità dei token A e B al primo token, verdetto secco;
- cot: ragionamento prima del verdetto, tre campioni a temperatura 0,7.
Ogni coppia è giudicata in tutti e due gli ordini (A = prima immagine data).
Uscite in /kaggle/working/giudice/ (jsonl per configurazione e riepilogo.json).
"""
import json, os, subprocess, sys, time
# Xet (default di huggingface-hub 2.x) si pianta su Kaggle a "Downloading bytes 0.00B":
# va spento PRIMA di importare huggingface_hub/transformers.
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "120"
from pathlib import Path

W = Path("/kaggle/working/giudice"); W.mkdir(parents=True, exist_ok=True)
MODELLO = "@@MODELLO@@"
REVISIONE = "@@REVISIONE@@"
CFG = "@@CFG@@".split(",")
LATO = int("@@LATO@@")  # lato lungo dell'immagine data al modello, in pixel

riep = {"inizio": time.strftime("%Y-%m-%d %H:%M:%S"), "modello": MODELLO, "revisione": REVISIONE,
        "cfg": CFG, "lato": LATO}
riep["gpu"] = subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader",
                             shell=True, capture_output=True, text=True).stdout.strip()
subprocess.run(f"{sys.executable} -m pip install -q -U bitsandbytes 'transformers>=4.57' accelerate",
               shell=True, check=True)
import torch
from PIL import Image
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

coppie = {}
for png in sorted(Path("/kaggle/input").rglob("*-[12].png")):
    coppie.setdefault(png.stem[:-2], {})[png.stem[-1]] = png
coppie = {k: v for k, v in coppie.items() if set(v) == {"1", "2"}}
riep["coppie"] = len(coppie)

t0 = time.time()
# I pesi vengono prima dal modello ufficiale su Kaggle Models, montato in
# /kaggle/input da "model_sources" (qwen-lm/qwen-3-vl/transformers/8b-instruct/1,
# Apache 2.0, stessi file e stesse dimensioni della revisione HF 0c351dd0, verificato
# il 2026-12-13): niente download da Hugging Face, che su Kaggle non scaricava un byte.
# Hugging Face resta solo come riserva, se il modello non e' montato.
PERCORSO = None
for cfg in sorted(Path("/kaggle/input").rglob("config.json")):
    if (cfg.parent / "model.safetensors.index.json").exists() and \
            "qwen3_vl" in cfg.read_text(errors="ignore"):
        PERCORSO = str(cfg.parent); riep["pesi"] = f"kaggle: {PERCORSO}"; break
if PERCORSO is None:
    from huggingface_hub import snapshot_download
    for tentativo in range(1, 6):  # scarico con ripresa: i file gia' scaricati non si rifanno
        try:
            PERCORSO = snapshot_download(MODELLO, revision=REVISIONE, max_workers=2)
            riep["pesi"] = "huggingface"
            break
        except Exception as e:
            print(f"download, tentativo {tentativo}/5 fallito: {e!r}", flush=True)
            if tentativo == 5:
                riep["errore"] = f"download: {e!r}"
                Path(W / "riepilogo.json").write_text(json.dumps(riep, indent=2)); raise
            time.sleep(20 * tentativo)
print("pesi da", riep["pesi"], flush=True)
proc = AutoProcessor.from_pretrained(PERCORSO)
q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                       bnb_4bit_compute_dtype=torch.float16)
m = Qwen3VLForConditionalGeneration.from_pretrained(PERCORSO, quantization_config=q,
                                                    device_map="auto", dtype=torch.float16)
m.eval(); riep["carica_s"] = round(time.time() - t0)
tok = proc.tokenizer
IDA = tok.encode("A", add_special_tokens=False)[0]; IDB = tok.encode("B", add_special_tokens=False)[0]

SISTEMA = ("Sei un grafico editoriale esperto di manuali di gioco di ruolo stampati "
           "(Adventure Path di Paizo, moduli di Wizards of the Coast). Giudichi solo "
           "l'impaginazione, non il contenuto del testo.")
DOMANDA = ("Ti mostro due pagine dello stesso libro, A e B, impaginate in modo diverso. "
           "Guarda margini, interlinea, gerarchia dei titoli e riquadri del testo da leggere "
           "ad alta voce. Le aree grigie sono immagini coperte: ignorale. "
           "Quale delle due pagine è impaginata meglio, come in un libro stampato professionale?")
SECCO = DOMANDA + " Rispondi con una sola lettera: A oppure B."
RAGIONATO = (DOMANDA + " Prima descrivi in poche frasi le differenze che vedi, poi chiudi "
             "con una riga «Verdetto: A» oppure «Verdetto: B».")


def immagine(p):
    im = Image.open(p).convert("RGB")
    s = LATO / max(im.size)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im


def ingresso(a, b, testo):
    msgs = [{"role": "system", "content": [{"type": "text", "text": SISTEMA}]},
            {"role": "user", "content": [{"type": "text", "text": "Pagina A:"}, {"type": "image", "image": a},
                                         {"type": "text", "text": "Pagina B:"}, {"type": "image", "image": b},
                                         {"type": "text", "text": testo}]}]
    return proc.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True,
                                    return_tensors="pt").to(m.device)


@torch.no_grad()
def prob_A(a, b):
    enc = ingresso(a, b, SECCO)
    lg = m(**enc).logits[0, -1, :].float()
    return torch.softmax(lg[[IDA, IDB]], dim=-1)[0].item()


@torch.no_grad()
def ragiona(a, b, k=3, temp=0.7, maxt=350):
    enc = ingresso(a, b, RAGIONATO)
    g = m.generate(**enc, max_new_tokens=maxt, do_sample=True, temperature=temp, top_p=0.8, top_k=20,
                   num_return_sequences=k)
    return tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def verdetto(t):
    v = t.rsplit("Verdetto", 1)[-1] if "Verdetto" in t else ""
    return 1.0 if "A" in v[:6] else 0.0 if "B" in v[:6] else 0.5


torch.manual_seed(20261209)
for cfg in CFG:
    t1 = time.time(); f = open(W / f"{cfg}.jsonl", "w")
    try:
        for cid, lati in coppie.items():
            uno, due = immagine(lati["1"]), immagine(lati["2"])
            for ordine, (a, b) in (("12", (uno, due)), ("21", (due, uno))):
                if cfg == "diretto":
                    righe = [(0, prob_A(a, b), None)]
                else:
                    righe = [(j, verdetto(t), t) for j, t in enumerate(ragiona(a, b))]
                for j, pa, testo in righe:
                    # p1: quanto il giudice preferisce l'immagine 1, qualunque sia l'ordine
                    r = {"id": cid, "ordine": ordine, "k": j, "cfg": cfg, "pA": pa,
                         "p1": pa if ordine == "12" else 1 - pa}
                    if testo is not None:
                        r["ragionamento"] = testo
                    f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            torch.cuda.empty_cache()
    except Exception as e:
        riep[f"{cfg}_errore"] = repr(e)
    f.close(); riep[f"{cfg}_s"] = round(time.time() - t1)
    riep["vram_picco_gb"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    (W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
riep["fine"] = time.strftime("%Y-%m-%d %H:%M:%S")
(W / "riepilogo.json").write_text(json.dumps(riep, indent=2))
print(json.dumps(riep, indent=2))
