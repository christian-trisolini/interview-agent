"""AMMINISTRAZIONE — ported verbatim from index_1.html QB.AMMINISTRAZIONE."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Fatture, pagamenti, scadenze, banche, archiviazione",
    attivita=[
        "Ciclo attivo (fatture emesse, incassi, solleciti)",
        "Ciclo passivo (fatture ricevute, pagamenti fornitori)",
        "Gestione scadenze clienti e fornitori",
        "Operazioni bancarie (bonifici, estratto conto)",
        "Scadenze fiscali e F24",
        "Archiviazione documentale",
        "Rapporto con commercialista",
        "Prima nota e riconciliazioni",
    ],
    domande=[
        Domanda(ctx="Ciclo passivo", q="Raccontami come gestisci una fattura che arriva da un fornitore — dalla mail o dalla posta, fino a quando viene pagata."),
        Domanda(ctx="Ciclo attivo", q="Come funziona quando devi emettere una fattura a un cliente? Da dove parte l'informazione che devi fatturare?"),
        Domanda(ctx="Scadenze", q="Come tieni traccia delle scadenze di pagamento — sia verso i fornitori, sia quelle dei clienti?"),
        Domanda(ctx="Banca", q="Quando fai un bonifico o guardi l'estratto conto — come funziona concretamente, cosa usi?"),
        Domanda(ctx="Archiviazione", q="Come archivi i documenti contabili? Fisicamente, digitalmente, o entrambi? Chi sa dove si trova cosa?"),
        Domanda(ctx="Commercialista", q="Come funziona il rapporto con il commercialista — cosa gli mandi, quando, in che formato?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che hai dovuto aspettare qualcosa prima di poter emettere una fattura o registrare un pagamento — cosa aspettavi esattamente?"),
        Trigger(tipo="WORKAROUND", q="Ci sono scadenze, solleciti o note che gestisci su un tuo Excel o su carta invece che nel gestionale?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="Le scadenze fiscali, i pagamenti IVA, i modelli F24 — se domani non ci sei tu, chi sa dove si trovano e come si fanno?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che una fattura aveva qualcosa di sbagliato — importo, codice, dati cliente — come l'hai scoperto e come hai risolto?"),
        Trigger(tipo="INFO MANCANTE", q="Ci sono momenti in cui devi registrare qualcosa ma ti manca un'informazione — un codice, una conferma d'ordine, un documento?"),
    ],
    sistemi=["Zucchetti", "TeamSystem", "SAP Business One", "Fattura Elettronica PA", "Home banking", "Excel", "Email", "Google Drive / Dropbox"],
    interfacce=["Fornitori (fatture passive)", "Clienti (fatture attive, incassi)", "Banca", "Commercialista esterno", "Resp. acquisti", "Direzione (approvazioni pagamenti)"],
    nota="Le scadenze fiscali quasi sempre esistono solo nella testa di una persona. Esplora quanto è documentato vs. \"lo so io\" — è quasi sempre SPOF critico.",
)
