# R-307: `skills-ref validate` accanto a `validate_skills.py`

Generato da `confronto_skills_ref.py --scrivi` con skills-ref 0.1.1. Non si
modifica a mano. Specifica: agentskills.io/specification, letta il 2026-12-22.

## Sulle skill del repo

Skill esaminate: 18. Bocciate da `validate_skills.py`: 0.
Bocciate da skills-ref: 0.

## Sulle sonde

I due validatori danno esiti diversi su 11 sonde su 22.

| Sonda | Che cosa prova | Specifica | Nostro | skills-ref | Primo motivo di skills-ref |
|---|---|---|---|---|---|
| minima | solo `name` e `description` | valida | valida | valida |  |
| campi-facoltativi | tutti i campi facoltativi | valida | valida | valida |  |
| **campo-sconosciuto** | un campo che la specifica non elenca | non lo dice | valida | non valida | Unexpected fields in frontmatter: versione. Only ['allowed-tools', 'compatibility', 'de... |
| **nome-maiuscolo** | `name` solo minuscole | non valida | valida | non valida | Skill name 'Nome-Maiuscolo' must be lowercase |
| **nome-trattino-iniziale** | `name` non inizia con un trattino | non valida | valida | non valida | Skill name cannot start or end with a hyphen |
| **nome-doppio-trattino** | `name` senza `--` | non valida | valida | non valida | Skill name cannot contain consecutive hyphens |
| **nome-sottolineato** | `name` solo lettere, numeri, trattini | non valida | valida | non valida | Skill name 'con_sottolineato' contains invalid characters. Only letters, digits, and hy... |
| nome-accentato | lettera accentata (la specifica dice `unicode` e `a-z`) | non lo dice | valida | valida |  |
| **nome-65** | `name` al massimo 64 caratteri | non valida | valida | non valida | Skill name 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' exceeds ... |
| nome-diverso | `name` uguale alla cartella | non valida | non valida | non valida | Directory name 'altra-cartella' must match skill name 'nome-diverso' |
| nome-mancante | `name` obbligatorio | non valida | non valida | non valida | Missing required field in frontmatter: name |
| descrizione-mancante | `description` obbligatoria | non valida | non valida | non valida | Missing required field in frontmatter: description |
| descrizione-vuota | `description` non vuota | non valida | non valida | non valida | Field 'description' must be a non-empty string |
| descrizione-oltre-1024 | `description` al massimo 1024 caratteri | non valida | non valida | non valida | Description exceeds 1024 character limit (1025 chars) |
| **compatibilita-oltre-500** | `compatibility` al massimo 500 caratteri | non valida | valida | non valida | Compatibility exceeds 500 character limit (501 chars) |
| **compatibilita-elenco** | `compatibility` è una stringa | non valida | valida | non valida | Field 'compatibility' must be a string |
| metadata-stringa | `metadata` è una mappa | non valida | valida | valida |  |
| **metadata-in-linea** | `metadata` scritta in linea (`{a: b}`) | valida | valida | non valida | Invalid YAML in frontmatter: While scanning |
| **strumenti-in-linea** | `allowed-tools` è una stringa, non un elenco | non valida | valida | non valida | Invalid YAML in frontmatter: While scanning |
| **chiave-doppia** | chiave ripetuta (YAML la vieta) | non lo dice | valida | non valida | Invalid YAML in frontmatter: While parsing |
| senza-frontmatter | il frontmatter è obbligatorio | non valida | non valida | non valida | SKILL.md must start with YAML frontmatter (---) |
| frontmatter-aperto | il frontmatter si chiude con `---` | non valida | non valida | non valida | SKILL.md frontmatter not properly closed with --- |

## Contro la specifica

- Non valide per la specifica e accettate dal nostro: `nome-maiuscolo`, `nome-trattino-iniziale`, `nome-doppio-trattino`, `nome-sottolineato`, `nome-65`, `compatibilita-oltre-500`, `compatibilita-elenco`, `metadata-stringa`, `strumenti-in-linea`.
- Non valide per la specifica e accettate da skills-ref: `metadata-stringa`.
- Valide per la specifica e bocciate dal nostro: nessuna.
- Valide per la specifica e bocciate da skills-ref: `metadata-in-linea`.

La colonna «Specifica» è un giudizio scritto a mano nelle sonde, sonda per sonda.

## Che cosa resta fuori dal confronto

- Il nostro controlla anche i link relativi, i `references/` non citati, i dati YAML,
  l'instradamento in `AGENTS.md` e gli strati di `ORCHESTRAZIONE.md`. skills-ref no.
- La specifica ammette qualunque cartella oltre a `scripts/`, `references/` e
  `assets/`, e nessuno dei due le controlla.
- Le sonde coprono i vincoli del frontmatter. Non provano tutto il YAML possibile.
