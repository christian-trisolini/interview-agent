"""LOGISTICA — ported verbatim from index_1.html QB.LOGISTICA."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Ricevimento merci, spedizioni, magazzino, trasportatori",
    attivita=[
        "Ricevimento merci e verifica DDT",
        "Scarico e stoccaggio",
        "Preparazione spedizioni (picking, imballaggio)",
        "Emissione documenti (DDT, CMR)",
        "Gestione trasportatori",
        "Monitoraggio giacenze",
        "Segnalazione riordini",
        "Movimentazione interna (WIP)",
        "Documentazione doganale (export)",
    ],
    domande=[
        Domanda(ctx="Ciclo in ingresso", q="Raccontami come funziona quando arriva una consegna da un fornitore — dall'arrivo del camion a quando la merce è sistemata e registrata."),
        Domanda(ctx="Ciclo in uscita", q="Come prepari una spedizione verso un cliente? Dalla lista di cosa spedire fino all'uscita del camion."),
        Domanda(ctx="Giacenze", q="Come tieni traccia di cosa c'è a magazzino? Come scopri che sta finendo qualcosa?"),
        Domanda(ctx="Urgenze", q="Quando la produzione ha bisogno urgente di un materiale che non c'è — come lo scopri e come gestisci l'urgenza?"),
        Domanda(ctx="Trasportatori", q="Con i trasportatori — come prenoti, come gestisci un ritardo o un danno a una spedizione?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che la produzione ha aspettato materiale non disponibile in magazzino — com'è andata, quanto ha aspettato?"),
        Trigger(tipo="WORKAROUND", q="Ci sono movimenti di magazzino — carichi, scarichi, trasferimenti — che non vengono registrati nel sistema?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="Le giacenze reali — quelle che sai tu, non quelle che dice il sistema — chi le conosce oltre a te?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che una spedizione è partita con qualcosa di sbagliato — quantità, prodotto, indirizzo — cosa è successo?"),
        Trigger(tipo="INFO MANCANTE", q="Capita di cercare qualcosa fisicamente e non trovarlo dove il sistema dice che dovrebbe essere?"),
    ],
    sistemi=["WMS / modulo ERP magazzino", "Zucchetti / TeamSystem", "Excel (giacenze parallele)", "Scanner barcode (se presente)", "DDT cartacei", "Portali GLS / DHL / SDA"],
    interfacce=["Fornitori (arrivi, DDT)", "Clienti (spedizioni, tracking)", "Produzione (prelievi, urgenze)", "Acquisti (riordini)", "Ufficio commerciale (date consegna)", "Qualità (materiali bloccati)"],
    nota="Frequente il doppio inventario: gestionale vs. giacenze reali a memoria. Quasi mai allineati — la divergenza è SPOF e fonte di errori ricorrenti.",
)
