"""MANUTENZIONE — ported verbatim from index_1.html QB.MANUTENZIONE."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Guasti, preventiva, ricambi critici, fermi macchina",
    attivita=[
        "Intervento a rottura (segnalazione → riparazione → test)",
        "Pianificazione manutenzione preventiva",
        "Esecuzione e registrazione interventi preventivi",
        "Gestione ricambi critici (stock, riordino)",
        "Rapporto con fornitori tecnici esterni",
        "Gestione fermi macchina",
        "Documentazione macchine (schede, manuali)",
        "Decisioni riparare vs. sostituire",
    ],
    domande=[
        Domanda(ctx="Ciclo guasto", q="Raccontami l'ultima volta che si è guastata una macchina — dalla segnalazione a quando era tornata operativa."),
        Domanda(ctx="Preventiva", q="Come funziona la manutenzione preventiva — hai un piano scritto, lo segui, come registri gli interventi?"),
        Domanda(ctx="Ricambi", q="I ricambi critici — come tieni traccia di cosa hai disponibile, come decidi quando riordinare?"),
        Domanda(ctx="Tecnici esterni", q="Quando non riesci a risolvere un guasto da solo — come decidi di chiamare un esterno, chi chiami, come funziona?"),
        Domanda(ctx="Conoscenza implicita", q="Le macchine più vecchie o particolari — c'è qualcosa sul loro funzionamento o difetti tipici che sai solo tu?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che la produzione ha aspettato che finissi una riparazione — quanto ci hai messo, cosa ti ha bloccato?"),
        Trigger(tipo="WORKAROUND", q="C'è qualche macchina che funziona con un aggiustamento temporaneo mai risolto definitivamente — \"tanto così funziona\"?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="Le macchine più particolari — i difetti ricorrenti, i trucchi per farle funzionare — chi lo sa oltre a te?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che è tornata a rompersi una macchina che avevi appena riparato — cos'era successo davvero?"),
        Trigger(tipo="INFO MANCANTE", q="Ci sono guasti in cui vorresti avere la storia di quella macchina — quante volte si è rotta, cosa era stato fatto — ma non la hai?"),
    ],
    sistemi=["CMMS (raro nelle PMI)", "Excel (registro interventi)", "Fogli cartacei reparto", "Gestionale (ricambi / acquisti)", "WhatsApp / Email (fornitori tecnici)", "Manuali PDF o cartacei"],
    interfacce=["Produzione (segnalazione guasti, priorità fermi)", "Acquisti (ricambi, ordini urgenti)", "Fornitori tecnici esterni (service)", "Direzione (decisioni investimento macchine)", "Magazzino (stoccaggio ricambi)"],
    nota="Conoscenza quasi sempre implicita e concentrata su una sola persona. I \"trucchi\" per le macchine vecchie, le soglie \"sentite a naso\" — tutto SPOF critico. Dedicare tempo al trigger DIPENDENZA.",
)
