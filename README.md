# AuditFlow — automated control reporting

Independent Python portfolio demo for synthetic financial operations. Generates fictional records, validates explicit illustrative rules, creates exception CSV, machine-readable summary, an offline HTML report and SHA-256 integrity manifest.

```mermaid
flowchart LR
 A[Synthetic CSV] --> B[Schema checks]
 B --> C[Quality and policy rules]
 C --> D[Exception detail]
 C --> E[Reconciled summary]
 D --> F[Integrity manifest]
 E --> F
```

## Quick start

```bash
python -m app --rows 1000
python -m unittest discover -s tests -v
```

Open `output/report.html` in your browser. The summary distinguishes flagged records from individual rule hits. A record can trigger several rules. Run with `--source input.csv` using the documented columns: record_id, date, account, amount_cents, currency, kyc_status, approval. Only fictional DEMO-prefixed accounts are expected.

The rule thresholds are invented for this exercise. They do not represent any law, regulator or employer's controls. Hashes detect changes when checked against a trusted expected digest; they do not prove compliance, authenticity or tamper resistance. No customer data is included. See [provenance](docs/PROVENANCE.md).

## Attribution

Portfolio owner: Subrina Rahman Faria. Newly developed with AI assistance; see the provenance note for the distinction from original internship work.
