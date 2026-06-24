"""PRODUZIONE — ported verbatim from index_1.html QB.PRODUZIONE."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Ordini di lavoro, macchine, pianificazione, scarti, turni",
    attivita=[
        "Ricezione ordine di lavoro / apertura commessa",
        "Pianificazione sequenza e macchine",
        "Avanzamento fasi di lavorazione",
        "Prelievo materiali da magazzino",
        "Gestione scarti e rilavorazioni",
        "Setup macchine e cambio formato",
        "Chiusura commessa e consuntivazione",
        "Interfaccia con qualità",
        "Gestione turni e presenze",
    ],
    domande=[
        Domanda(ctx="Apertura ciclo", q="Raccontami come funziona quando arriva un nuovo ordine di produzione — da dove arriva l'informazione, cosa fai per primo?"),
        Domanda(ctx="Pianificazione", q="Come decidi cosa produrre prima e con quale macchina? La pianificazione la fai tu, arriva dall'alto, o è un mix?"),
        Domanda(ctx="Avanzamento", q="Quando una fase di lavorazione è finita — come lo registri, a chi lo comunichi e come?"),
        Domanda(ctx="Scarti", q="Quando c'è uno scarto o una rilavorazione — come lo gestisci, chi lo registra, dove finisce quell'informazione?"),
        Domanda(ctx="Chiusura", q="Come chiudi una commessa? Cosa fai concretamente — nel sistema o su carta — per dichiarare quell'ordine finito?"),
        Domanda(ctx="Fermo macchina", q="Raccontami l'ultimo fermo macchina significativo — come l'hai scoperto, cosa hai fatto nell'immediato, cosa dopo?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che la produzione si è fermata aspettando qualcosa — materiale, informazione, attrezzatura — cosa aspettavate esattamente?"),
        Trigger(tipo="WORKAROUND", q="Ci sono informazioni di produzione che dovreste avere nel sistema ma tenete su carta, lavagna o Excel di reparto?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="La pianificazione giornaliera, la sequenza delle macchine — se domani non ci sei tu, chi sa come si fa?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che è stata prodotta una serie di pezzi sbagliati o fuori specifica — come l'avete scoperto e cosa è successo?"),
        Trigger(tipo="INFO MANCANTE", q="Capita di iniziare una lavorazione e scoprire a metà che manca qualcosa — un disegno, una specifica, un materiale?"),
    ],
    sistemi=["MES (vari)", "Zucchetti / TeamSystem produzione", "Fogli di lavoro cartacei", "Lavagna reparto", "WhatsApp (capimacchina)", "Excel", "AS400 (se legacy)"],
    interfacce=["Magazzino / logistica", "Qualità (controlli in corso)", "Manutenzione (guasti, fermi)", "Acquisti (urgenze materiali)", "Ufficio commerciale (date consegna)", "Direzione"],
    nota="Quasi sempre esistono due sistemi paralleli: gestionale ufficiale e sistema reale (lavagna, WhatsApp, Excel). Mappare entrambi — la divergenza è uno dei deliverable più preziosi.",
)
