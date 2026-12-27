# Provenance

`jvs_q_r21-rate.tsv.gz` (sha256 4d846dbd3d2c491d125cbd9a0e7540be79d7b1489e954d4ad2a2afc130bc12cf): first of two extracts from Eurostat's table "Job vacancy statistics by NACE Rev. 2.1 activity - quarterly data" (jvs_q_r21, https://doi.org/10.2908/JVS_Q_R21), taken from its API on 27 December 2026 with User-Agent `DataHub (+https://datahub.io)`: all sectors except farming (B-T), firms of every size, not adjusted for season.

- `jvs_q_r21-rate.tsv.gz`: job vacancy rate (JVR).
- `jvs_q_r21-number.tsv.gz`: number of job vacancies (JOBVAC).

They are snapshots; the scheduled job updates `data/` only.

Licence: Eurostat allows reuse, commercial or not, with credit (https://ec.europa.eu/eurostat/help/copyright-notice). This dataset is CC BY 4.0. Eurostat is not responsible for the result.

Changes made: the two joined into one row per country and quarter; averages of four quarters worked out; an older make-up of the euro area left out; Greece coded GR. No figure altered.
