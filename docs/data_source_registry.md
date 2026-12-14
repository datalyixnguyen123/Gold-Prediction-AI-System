
# Gold Prediction AI System – Data Source Registry

**Document ID:** GAI-DG-001  
**Version:** 1.0 – Revised Draft  
**Status:** Proposed – Pre-Implementation  
**Last Updated:** 14 December 2026  
**Owner:** Research Lead / Data Governance  
**Scope:** Gold Market Intelligence & Decision Support System

---

## 1. Purpose

This document is the single source of truth for external data sources considered for GoldAI.
It defines:
- What data the system needs.
- Which providers may supply that data.
- The authority, reliability and limitations of each source.
- The legal and contractual conditions for accessing, storing and using data.
- Data collection, timestamp and quality requirements.
- Source approval, fallback and suspension rules.

The registry supports the system operating framework and its research requirements. It does not establish that any source has already been integrated or approved for production.

**Core principle:**
> The system shall select data sources based on research relevance, verifiable provenance, data quality and lawful usage rights. API availability or public accessibility alone does not constitute permission for every intended use.

---

## 2. Source Classification and Approval Status

### 2.1 Source authority tiers

| Tier | Classification | Description |
|---|---|---|
| Tier 1 | Primary / Official | Data published by the organization responsible for the original observation, quotation, policy or statistic. |
| Tier 2 | Institutional / Authoritative | Data aggregated or distributed by a recognized institution, subject to its own methodology and underlying provider rights. |
| Tier 3 | Secondary / Discovery | News, commentary, aggregators and other secondary sources used for discovery or corroboration. |


### 2.2 Source lifecycle

| Status | Meaning |
|---|---|
| PROPOSED | Identified as potentially useful; not yet validated. |
| TESTED | Technical access and/or data structure has been tested and documented. |
| APPROVED FOR RESEARCH | Rights, provenance, data quality and research suitability have been reviewed for a defined internal research purpose. |
| APPROVED FOR PRODUCTION | Technical, legal, operational and governance requirements have been satisfied for the approved production use. |
| SUSPENDED | Temporarily unavailable, unreliable, non-compliant or under review. |
| RETIRED | No longer used by GoldAI. |

A source may be approved for one purpose but not another. Approval must specify the permitted use.

### 2.3 Usage-rights classification

Every source must be assessed separately for:
1. Access rights – permission to access the source or API.
2. Internal research rights – permission to use the data for internal analysis.
3. Storage rights – permission to retain raw and processed historical observations.
4. Model development rights – permission to use the data for feature engineering, model training, validation and backtesting.
5. Derived data rights – permission to calculate indicators, statistics, forecasts and reports.
6. Redistribution rights – permission to share source data or derived outputs externally.

Redistribution is not automatically required for MVP. However, rights for internal research, storage and model development must be established before using data for those purposes.

---

## 3. Initial Source Registry

The following sources form the initial candidate registry. Statuses are proposed based on publicly available documentation and preliminary verification. They are not production approvals.

### 3.1 Vietnam Domestic Gold Market

**Research requirement:** Observe provider-specific domestic gold quotations, product differences, buy/sell spreads and domestic market behavior.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| DOM-01 | SJC official price publication | SJC bar and ring buy/sell quotations, product type, unit, timestamp | Tier 1 for SJC quotations | PROPOSED – usage rights pending |
| DOM-02 | PNJ official price publication | Product-level buy/sell quotations, region, unit, timestamp | Tier 1 for PNJ quotations | PROPOSED – usage rights pending |
| DOM-03 | DOJI official price publication | Product-level buy/sell quotations, region, unit, timestamp | Tier 1 for DOJI quotations | PROPOSED – usage rights pending |
| DOM-04 | Licensed domestic market-data provider | Historical provider-level quotations, where licensed | Tier 2, subject to provider provenance | PENDING – provider not selected |

Official provider websites:

- SJC: https://sjc.com.vn/gia-vang-online
- PNJ: https://www.pnj.com.vn/site/gia-vang
- DOJI: https://banggia.doji.vn

**Usage conditions and restrictions:**

- Public visibility of a quotation does not automatically authorize automated collection, long-term storage, model training or redistribution.
- Direct automated collection must not be enabled until the relevant terms or written permission establish the intended rights.
- A licensed provider must identify the original quotation provider, product, observation time and any transformation applied.
- Third-party aggregated prices must not be relabeled as direct SJC, PNJ or DOJI observations unless their provenance is demonstrable.
- If no lawful source is available, the relevant domestic quotation remains unavailable. GoldAI must not fabricate or infer a provider's actual buy/sell quotation from another provider.

**Initial decision:** Retain the domestic gold data requirement, but make automated collection conditional on verified usage rights or a suitable licensed data agreement.

### 3.2 International Gold Market

**Research requirement:** Obtain international gold reference prices and, when justified, continuous market prices.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| INT-01 | Frankfurter XAU reference rates | Daily gold reference rates and historical observations | Tier 2 aggregator of official/reference providers | CANDIDATE – provider-level rights pending |
| INT-02 | World Bank Commodity Pink Sheet | Monthly and annual gold price history | Tier 2 institutional dataset | CANDIDATE – dataset license verification required |
| INT-03 | Licensed continuous XAU/USD provider | Continuous or intraday XAU/USD data | Tier 2, subject to provider license and methodology | PENDING – provider not selected |
| INT-04 | LBMA Gold Price | AM/PM benchmark observations | Tier 1 benchmark administrator | PENDING – benchmark licensing review |

Reference URLs:

- Frankfurter: https://frankfurter.dev/
- Frankfurter XAU: https://frankfurter.dev/currencies/xau/
- World Bank Commodity Markets: https://www.worldbank.org/en/research/commodity-markets
- LBMA Gold Price: https://www.lbma.org.uk/prices-and-data/lbma-gold-price

**Frankfurter conditions:**

Frankfurter provides reference rates collected from central banks and other official institutions. Its software is open source under the MIT License, but the underlying data are not automatically licensed under MIT.

The terms of the underlying data provider continue to apply. Frankfurter also warns that rates may be delayed, missing or revised, and that blended rates are its own calculations rather than official rates from a particular institution.

GoldAI must therefore:

- Record the selected underlying provider where available.
- Review that provider's terms before approving the relevant series.
- Preserve the observation date and retrieval timestamp.
- Distinguish reference rates from executable market prices.
- Avoid describing aggregated or daily reference data as real-time XAU/USD spot prices.

Frankfurter XAU reference rates are a candidate for daily historical research, not an approved intraday market-data feed.

**World Bank conditions:**

World Bank Commodity Pink Sheet provides monthly and annual commodity-price history, including gold. The World Bank's default open-data license is CC BY 4.0 for datasets produced by the World Bank and distributed as open data. Dataset-specific metadata and licensing must still be checked before use.

If the applicable dataset is confirmed under CC BY 4.0, GoldAI must provide appropriate attribution and indicate material modifications.

The Pink Sheet is suitable for long-term historical research and macroeconomic analysis. It is not a substitute for daily or intraday XAU/USD data.

**LBMA conditions:**

LBMA Gold Price is a benchmark, not a continuous spot-price feed. Website display access does not automatically grant benchmark usage, storage or redistribution rights.

Do not use LBMA benchmark data for production valuation or redistribution until the applicable license is confirmed.

**Continuous XAU/USD conditions:**

A licensed provider must explicitly permit the intended internal research, historical storage, quantitative analysis and model-development use. Redistribution rights must be reviewed separately.

### 3.3 Foreign Exchange – USD/VND

**Research requirement:** Obtain an appropriately defined USD/VND reference or market rate for currency conversion and domestic-versus-international gold analysis.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| FX-01 | SBV official publication | Official central/reference rate, where published | Tier 1 | PROPOSED – direct retrieval pending |
| FX-02 | Frankfurter USD/VND | Daily reference-rate observations | Tier 2 aggregator | CANDIDATE – underlying provider rights pending |
| FX-03 | Licensed FX data provider | Historical market FX observations, if required | Tier 2 | PENDING – provider not selected |
| FX-04 | Commercial bank publication | Bank-specific buying/selling quotations | Tier 1 for that bank's own quotation | SUPPORTING – usage rights pending |

Relevant URLs:

- State Bank of Vietnam: https://www.sbv.gov.vn
- Frankfurter VND: https://frankfurter.dev/currencies/vnd/

**Important distinctions:**

The following are different data requirements and must not be merged:

- SBV central rate.
- SBV reference buying/selling rates, where applicable.
- Commercial-bank buying/selling rates.
- Aggregated market reference rates.

Frankfurter USD/VND must not be labeled as an SBV central rate or an executable commercial-bank quotation.

Commercial-bank rates may be used only as bank-specific observations after usage rights and data provenance are verified.

**Initial decision:**

- Keep SBV as the preferred source when the research question specifically requires the official central rate.
- Use Frankfurter as a candidate daily reference-rate source after provider-level rights review.
- Use a licensed FX provider if GoldAI later requires more suitable market observations.
- If no suitable source is approved, omit FX-dependent calculations rather than silently substituting another rate type.

### 3.4 Macroeconomic and Financial Indicators

**Research requirement:** Monitor the macroeconomic variables that may influence international gold prices.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| MAC-01 | U.S. Treasury | Nominal Treasury yields and real Treasury yields | Tier 1 | CANDIDATE – official XML documented |
| MAC-02 | BLS | CPI, employment and labor-market statistics | Tier 1 | CANDIDATE – public API terms documented |
| MAC-03 | BEA | PCE price index and related national economic accounts | Tier 1 | CANDIDATE – API and dataset terms review required |
| MAC-04 | Federal Reserve Board | FOMC statements, minutes, policy releases and economic projections | Tier 1 | CANDIDATE – content-specific rights review |
| MAC-05 | FRED/ALFRED | Selected macroeconomic series and historical vintages | Tier 2 distribution platform | CONDITIONAL – series-level rights review |

Reference URLs:

- U.S. Treasury: https://home.treasury.gov/resource-center/data-chart-center/interest-rates
- Treasury XML documentation: https://home.treasury.gov/treasury-daily-interest-rate-xml-feed
- BLS API: https://www.bls.gov/developers/
- BLS API Terms: https://www.bls.gov/developers/termsOfService.htm
- BEA API: https://apps.bea.gov/api/
- Federal Reserve: https://www.federalreserve.gov/monetarypolicy.htm
- FRED API Terms: https://fred.stlouisfed.org/docs/api/terms_of_use.html

**U.S. Treasury:**

The official XML feed provides daily Treasury yield data, including nominal and real yield curves. Its published documentation describes the available feed structures and historical coverage.

The observations are based on indicative market quotations and must not be represented as actual transaction prices.

**BLS:**

BLS provides a public API and terms for secondary use. Users must cite the retrieval date and state that BLS cannot vouch for analyses performed after retrieval. API access limitations must be respected.

**BEA:**

Use BEA's official API and publications as primary candidates. Before approval, preserve the applicable API terms and any dataset-specific restrictions. Do not infer unrestricted commercial or model-training rights solely from public API availability.

**Federal Reserve Board:**

The Board states that, unless otherwise indicated, information on its website is public domain and may be copied and distributed with attribution. Third-party materials, photos, graphics and other specially identified content may have separate restrictions.

Use official statements, minutes and policy publications for policy-event verification. Review individual content rights before copying or redistributing protected materials.

**FRED/ALFRED:**

FRED remains an optional distribution and historical-vintage platform, not the default primary source.

Its API terms explicitly state that underlying series may belong to third parties and that API availability does not override those owners' rights.

Each series must be reviewed individually for copyright labels, permitted internal commercial use, storage, redistribution and model-development rights.

### 3.5 Gold Supply, Demand and Investment Flows

**Research requirement:** Understand gold ETF flows, central-bank demand, investment demand, jewelry demand and supply-side developments.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| GOLD-01 | World Bank Commodity Pink Sheet | Monthly gold price history | Tier 2 institutional dataset | CANDIDATE – license verification required |
| GOLD-02 | World Gold Council Goldhub | Gold ETF flows, holdings, supply and demand | Tier 2 institutional research source | CONDITIONAL – dataset-specific usage rights pending |

Reference URLs:

- World Bank: https://www.worldbank.org/en/research/commodity-markets
- World Gold Council: https://www.gold.org/goldhub/data

**World Gold Council conditions:**

Goldhub provides valuable market research and data, but public availability, registration access or downloadable files do not automatically establish unrestricted rights for storage, commercial use, model training or redistribution.

GoldAI must review the applicable terms for each dataset before use.

Do not treat monthly or quarterly ETF and supply-demand data as real-time market observations.

### 3.6 Policy, Regulatory and Event Intelligence

**Research requirement:** Detect, verify and assess policy or regulatory developments affecting domestic and international gold markets.

| ID | Source | Data required | Authority | Proposed status |
|---|---|---|---|---|
| POL-01 | Vietnam National Legal Database | Official legal documents, effective dates and amendments | Tier 1 | CANDIDATE – document-level validation |
| POL-02 | Government Document Portal | Government decisions, resolutions and official announcements | Tier 1 | CANDIDATE – document-level validation |
| POL-03 | State Bank of Vietnam | Monetary, banking, foreign-exchange and gold-market policy announcements | Tier 1 | CANDIDATE – direct retrieval validation |
| POL-04 | Relevant foreign central banks and government agencies | Monetary-policy statements, regulations and official releases | Tier 1 | CANDIDATE – source-specific rights review |

Reference URLs:

- Vietnam National Legal Database: https://vbpl.moj.gov.vn
- Government Document Portal: https://vanban.chinhphu.vn
- State Bank of Vietnam: https://www.sbv.gov.vn
- Federal Reserve: https://www.federalreserve.gov

Policy intelligence must preserve the original document, issuing authority, publication date, effective date, amendments and current legal status.

News and secondary commentary may be used to discover potential events, but must not replace official legal or regulatory verification.

---

## 4. MVP Source Priorities

The MVP should prioritize data that can be used lawfully, consistently and with sufficient historical coverage.

| Priority | Data requirement | Preferred source | Fallback / alternative | MVP decision |
|---|---|---|---|---|
| P0 | International gold daily reference | Frankfurter XAU, after provider-level rights approval | World Bank monthly history for long-term research | Candidate |
| P0 | USD/VND daily reference | Frankfurter VND, after provider-level rights approval | Licensed FX source | Candidate |
| P0 | U.S. nominal and real yields | U.S. Treasury direct | None assumed | Candidate |
| P0 | U.S. CPI and employment | BLS direct | None assumed | Candidate |
| P0 | U.S. monetary-policy events | Federal Reserve direct | None assumed | Candidate |
| P0 | Vietnam gold-market quotations | Licensed SJC/PNJ/DOJI data or written permissions | No equivalent fallback assumed | Pending |
| P1 | PCE inflation | BEA direct | None assumed | Candidate |
| P1 | Gold ETF and supply-demand data | World Gold Council | World Bank for monthly price history only | Conditional |
| P1 | Official Vietnam policy documents | Government and SBV sources | Legal database | Candidate |
| P2 | Continuous XAU/USD | Licensed market-data provider | None assumed | Pending |
| P2 | LBMA benchmark | Licensed LBMA data access | Frankfurter reference data for a different research purpose | Pending |

**MVP constraint:** GoldAI must not claim to forecast domestic SJC prices until a sufficiently reliable and lawfully usable domestic historical dataset has been obtained and validated.

If domestic price data remain unavailable, the MVP may proceed with international gold research while clearly excluding domestic price forecasts and premium calculations.

---

## 5. Standard Source Record

Each source record must contain the following fields:

| Field | Description |
|---|---|
| Source ID | Unique source identifier |
| Source Name | Official provider or dataset name |
| Source URL | Official documentation or data endpoint |
| Source Tier | Tier 1, Tier 2 or Tier 3 |
| Data Category | Domestic gold, international gold, FX, macro, policy, etc. |
| Data Fields | Exact variables or observations supplied |
| Market / Product | Relevant market, quotation or instrument |
| Jurisdiction | Country or governing authority |
| Update Frequency | Intraday, daily, weekly, monthly, quarterly or event-driven |
| Observation Convention | Meaning and reference time of the observation |
| Publication Time | When the source publishes the data |
| Access Method | API, XML, CSV, licensed feed, manual publication or other approved method |
| Usage Rights | Access, research, storage, model development and redistribution permissions |
| License / Terms URL | Applicable legal or contractual terms |
| Attribution Requirement | Required source citation or notice |
| Technical Status | PROPOSED, TESTED, APPROVED, SUSPENDED or RETIRED |
| Usage Approval | Approved purpose and restrictions |
| Reliability Notes | Known limitations, delays, revisions and methodology |
| Fallback Source | Approved alternative, if any |
| Owner | Responsible GoldAI role |
| Last Tested | Last technical validation date |
| Last Rights Review | Last legal/contractual review date |
| Next Action | Remaining validation or approval task |

A source may not be approved if its identity, provenance or usage rights cannot be established.

---

## 6. Data Capture and Timestamp Rules

GoldAI must preserve point-in-time integrity.

### 6.1 Required timestamps

| Field | Meaning |
|---|---|
| observation_time | Time represented by the market or economic observation |
| publication_time | Time the provider published the observation |
| first_seen_time | First time GoldAI detected the observation |
| retrieved_at | Time GoldAI retrieved the source |
| available_at | Time the information became available for use in a simulated or actual research process |
| effective_at | Time a policy or regulation became effective |
| revision_time | Time a previously published observation was revised |

All timestamps must preserve the original timezone and be normalized to UTC for system-wide processing.

### 6.2 Missing timestamps

- Do not invent a publication time.
- Do not use retrieval time as a substitute for source publication time.
- If a provider does not publish a timestamp, record it as unavailable.
- Preserve the original date and source context.
- Flag observations whose publication or availability time cannot be established.

### 6.3 Historical integrity

Historical datasets must preserve original values and subsequent revisions where available.

Backtesting must use only information available at the simulated forecast origin.

Where a provider supports historical vintages, retain the relevant vintage or publication context.

---

## 7. Initial Data Quality Controls

Every approved source must be subject to the following controls.

| Control | Validation requirement |
|---|---|
| Completeness | Required fields are present |
| Validity | Values, units and formats are valid |
| Timeliness | Observation is sufficiently fresh for its intended use |
| Consistency | Related values and units are comparable |
| Provenance | Provider and source record are identifiable |
| Revision integrity | Revisions are preserved and traceable |
| Availability integrity | Historical simulations use only information available at the relevant time |
| Rights compliance | Collection and usage remain within approved rights |

### 7.1 Source-specific validation

For domestic gold:

- Product identity and quotation type must be preserved.
- Buy and sell prices must remain separate.
- Units and regions must be explicit.
- Provider timestamps must not be confused with retrieval timestamps.

For international gold:

- Currency and weight units must be explicit.
- Daily reference prices must not be represented as intraday executable prices.
- Benchmark and spot data must remain separate.

For FX:

- Base and quote currencies must be explicit.
- Central rates, bank rates and aggregated reference rates must remain separate.

For macroeconomic data:

- Preserve observation date, release date and revision history.
- Distinguish preliminary, revised and final values where applicable.

### 7.2 Exception handling

When a source fails validation:

1. Mark the affected observation as invalid, missing or delayed.
2. Record the exception and source response.
3. Attempt a fallback only if it is already approved for that specific data requirement.
4. Preserve the fallback provider identity.
5. Disable dependent calculations when no suitable source is available.

Missing data must never be silently replaced with zero or another provider's value.

---

## 8. Source Approval and Change Control

### 8.1 Approval requirements

Before a source is approved for research, GoldAI must verify:

- Provider identity and provenance.
- Data relevance and methodological suitability.
- Technical accessibility.
- Applicable access terms.
- Internal research rights.
- Historical storage rights.
- Model development rights, if model use is intended.
- Attribution and notice requirements.
- Known data limitations.

Before production approval, GoldAI must additionally validate:

- Repeatable extraction.
- Monitoring and failure handling.
- Historical coverage.
- Data-quality controls.
- Operational ownership.
- Security and credential management.
- Ongoing legal and contractual compliance.

### 8.2 Fallback rules

A fallback is valid only when it satisfies the same data requirement or is explicitly approved as a different, clearly labeled data type.

Examples:

- Frankfurter USD/VND reference rate cannot replace an SBV central rate.
- Commercial-bank USD/VND quotation cannot be relabeled as the SBV rate.
- World Bank monthly gold price cannot replace continuous XAU/USD.
- International gold price cannot replace SJC buy/sell quotations.
- Secondary news cannot replace an official legal document.

### 8.3 Restricted or unsuitable providers

The following must not be treated as approved defaults:

- Metals-API: do not use without written confirmation that the intended model-development, storage and internal research use is permitted under the applicable plan and terms.
- Twelve Data: do not use without confirmation that the relevant license permits GoldAI's intended data storage, analytics and model-development use.
- Any provider with unclear ownership, unclear redistribution rights or restrictive competitive-product clauses.
- Any website where collection would require bypassing access controls or violating applicable terms.

A paid subscription or API key does not automatically establish model-training or redistribution rights.

### 8.4 Change control

Any source addition, replacement or material change must update this registry.

The update must include:

- Reason for the change.
- Previous and replacement provider.
- Data comparability assessment.
- Rights and license review.
- Technical validation result.
- Effective date.
- Impact on historical datasets and research continuity.

No separate source-list or source-evaluation document is required. This registry remains the canonical record.

---

## 9. Initial Collection Approach

The initial approach should be controlled and conservative.

### Phase A – Source validation

- Confirm the official source or licensed provider.
- Save the applicable terms and license evidence.
- Verify data fields, units and timestamps.
- Confirm whether historical data are available.
- Test representative retrievals.
- Record limitations and exceptions.

### Phase B – Controlled collection

After approval:

- Collect domestic gold quotations only through approved access methods.
- Collect daily reference rates at documented observation dates.
- Collect Treasury and macroeconomic releases according to their publication schedules.
- Capture policy events when official documents are published.
- Preserve raw observations separately from normalized and derived values.

### Phase C – Automation

Automate only after:

- Access and usage rights are established.
- The extraction method is stable.
- Validation rules are implemented.
- Rate limits and access conditions are understood.
- Failure and fallback handling are tested.

GoldAI must not introduce scraping as a default collection method simply because a website has no public API.

---

## 10. Open Source Decisions

The following issues remain unresolved and must be tracked within this registry.

| Issue | Required decision |
|---|---|
| Domestic gold historical data | Identify a licensed provider or obtain written permissions for relevant provider data |
| Frankfurter XAU | Select the underlying provider and verify its usage terms |
| Frankfurter USD/VND | Select the underlying provider and verify its usage terms |
| Continuous XAU/USD | Select a licensed provider and confirm model-development and storage rights |
| SBV central rate | Confirm direct official retrieval and historical availability |
| World Bank Pink Sheet | Confirm the exact dataset license and attribution requirements |
| World Gold Council | Confirm dataset-level storage and model-use rights |
| BLS | Preserve API terms, retrieval dates and attribution requirements |
| BEA | Complete API and dataset-specific terms review |
| FRED/ALFRED | Review each selected series and historical-vintage use |
| Domestic collection cadence | Determine after technical and rights validation |
| Redistribution | Define separately if GoldAI later publishes data or research outputs externally |

No unresolved item should be represented as completed or legally approved.

---

## 11. Maintenance and Ownership

| Responsibility | Owner |
|---|---|
| Registry ownership and approval coordination | Research Lead |
| Source discovery and validation | Market Intelligence / Data Owner |
| Technical extraction and monitoring | Data Operations |
| Dataset and methodology review | Relevant Research Analyst |
| Usage-rights and contractual review | Authorized legal/compliance reviewer where required |
| Material source-change approval | Research Lead and relevant governance owner |

Review cadence:

- Monthly: review source availability, quality, rights changes and known exceptions.
- On material change: review immediately if a provider changes its terms, endpoint, methodology, ownership or publication practice.
- Before production: repeat technical and rights checks.
- On suspension: document the reason, affected datasets and conditions for reinstatement.

The registry must preserve the date and evidence of each material review.

---

## 12. Relationship with Other GoldAI Documents

This registry is the single canonical source for source identity, access conditions, usage rights, validation status and source limitations.

It is aligned with:

- **Project Scope & Intelligence Requirements:** Defines what intelligence and data GoldAI needs.
- **Operational Framework:** Defines how GoldAI operates, governs research and manages evidence.
- **Data Source Registry:** Defines where the data comes from, how it may be accessed and used, and whether it is approved.

No separate overlapping source-list, source-evaluation or data-governance document should be created unless a distinct operational requirement emerges.

---

**Operating principle:**

> Prefer a smaller, traceable and lawfully usable dataset over a larger dataset whose provenance, rights or historical integrity cannot be established.
