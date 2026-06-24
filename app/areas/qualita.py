"""QUALITA — ported verbatim from index_1.html QB.QUALITA."""
from __future__ import annotations

from app.areas.models import AreaConfig, Domanda, Trigger

CONFIG = AreaConfig(
    desc="Controlli, non conformità, certificazioni, tracciabilità",
    attivita=[
        "Controllo in accettazione (materiali)",
        "Controllo in corso di produzione",
        "Collaudo prodotto finito",
        "Apertura e gestione non conformità (NC)",
        "Azioni correttive e chiusura NC",
        "Gestione reclami clienti",
        "Rapporto con fornitori su qualità",
        "Tracciabilità lotti",
        "Manutenzione certificazioni ISO",
    ],
    domande=[
        Domanda(ctx="Accettazione", q="Raccontami come funziona un controllo in accettazione — quando arriva la merce, cosa fai concretamente, passo per passo?"),
        Domanda(ctx="Non conformità", q="Come gestisci una non conformità dalla scoperta alla chiusura — chi la apre, chi la gestisce, come si chiude?"),
        Domanda(ctx="Reclami", q="Quando arriva un reclamo da un cliente — come si avvia il processo, cosa fai per primo?"),
        Domanda(ctx="Tracciabilità", q="Come mantieni la tracciabilità di un lotto — da dove viene, dove è andato, come la recuperi se richiesta?"),
        Domanda(ctx="Certificazioni", q="Come mantieni le certificazioni ISO concretamente durante l'anno, non solo durante gli audit?"),
    ],
    triggers=[
        Trigger(tipo="ATTESA", q="L'ultima volta che la produzione ha dovuto aspettare l'esito di un tuo controllo per andare avanti — quanto ha aspettato, perché?"),
        Trigger(tipo="WORKAROUND", q="Ci sono controlli che fate regolarmente ma non vengono mai registrati formalmente — vanno a voce, su carta volante, su WhatsApp?"),
        Trigger(tipo="DIPENDENZA CRITICA", q="Le procedure ISO, i moduli di controllo, i registri — se domani non ci sei tu, chi sa dove si trovano e come si usano?"),
        Trigger(tipo="ERRORE RICORRENTE", q="L'ultima volta che un pezzo difettoso è arrivato al cliente — com'è successo, cosa avete scoperto, come avete gestito?"),
        Trigger(tipo="INFO MANCANTE", q="Ci sono decisioni di accettare o rifiutare materiale dove vorresti avere più dati prima di decidere?"),
    ],
    sistemi=["Software qualità (vari)", "Excel (registri NC)", "Gestionale (abbinamento NC)", "Moduli cartacei", "Email (reclami)", "SharePoint / Drive (procedure)"],
    interfacce=["Fornitori (problemi qualità, resi)", "Clienti (reclami, tracciabilità)", "Produzione (NC in corso)", "Magazzino (materiali in quarantena)", "Acquisti (qualifica fornitori)", "Direzione (KPI qualità)"],
    nota="In molte PMI qualità = una sola persona. Chiedere: \"In tua assenza, chi gestisce una NC durante la produzione?\" La risposta è quasi sempre DIPENDENZA CRITICA.",
)
