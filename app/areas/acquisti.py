"""ACQUISTI — ported verbatim from index_1.html QB.ACQUISTI."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Fornitori, ordini, trattative, urgenze, lead time",
    attivita=[
        "Ricezione richieste d'acquisto interne",
        "Selezione fornitore e richiesta offerta",
        "Emissione ordine di acquisto",
        "Monitoraggio lead time e solleciti",
        "Gestione urgenze e forniture spot",
        "Valutazione e qualifica fornitori",
        "Negoziazione e listini",
        "Gestione NC fornitore",
        "Albo fornitori",
    ],
    domande=[
        Domanda(ctx="Ciclo standard", q="Raccontami come funziona quando arriva una richiesta d'acquisto — chi te la fa, come arriva, cosa fai dalla richiesta all'ordine?"),
        Domanda(ctx="Selezione fornitore", q="Come scegli da quale fornitore comprare? Hai un albo formale, usi sempre gli stessi, quando ne cerchi uno nuovo?"),
        Domanda(ctx="Ordine", q="Come emetti l'ordine di acquisto — nel gestionale, via email, su carta? Cosa succede dopo?"),
        Domanda(ctx="Monitoraggio", q="Dopo aver mandato un ordine, come tieni traccia se arriverà in tempo? Come gestisci un ritardo?"),
        Domanda(ctx="Urgenze", q="Le urgenze — quando produzione ha bisogno di qualcosa subito — come le gestisci concretamente?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che hai dovuto aspettare un'approvazione interna prima di emettere un ordine — chi dovevi aspettare, quanto ci ha messo?"),
        Trigger(tipo="WORKAROUND", q="Ci sono acquisti che fai senza l'ordine formale — un messaggio diretto al fornitore, un acquisto diretto, un accordo verbale?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="I contatti con i fornitori strategici — i prezzi reali, le condizioni non scritte, gli accordi verbali — chi li conosce oltre a te?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che è arrivata merce sbagliata o in quantità errata — com'era successo e come l'hai gestito?"),
        Trigger(tipo="INFO MANCANTE", q="Ci sono momenti in cui devi decidere se ordinare ma non hai le informazioni — giacenze, date produzione, previsioni?"),
    ],
    sistemi=["Gestionale (ordini acquisto)", "Email", "Excel (listini, confronto offerte)", "WhatsApp (fornitori diretti)", "Portali fornitori (se presenti)", "Zucchetti / TeamSystem"],
    interfacce=["Produzione / magazzino (richieste, urgenze)", "Fornitori (ordini, trattative)", "Amministrazione (abbinamento ordine-fattura)", "Direzione (approvazioni importi)", "Qualità (qualifica fornitori)"],
    nota="Gli accordi verbali con fornitori storici sono SPOF sottovalutato — prezzi, deroghe, condizioni extra-listino che esistono solo nella testa della persona.",
)
