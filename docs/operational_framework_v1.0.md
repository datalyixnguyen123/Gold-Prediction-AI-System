
# Gold Prediction AI System – Operational Framework v1.0
## Hybrid Intelligence Operation for Gold Market Research, Forecasting & Decision Support

**Document type:** Operational Framework  
**Version:** 1.0  
**Status:** Proposed operating model – pre-implementation  
**Operating model:** Hybrid Intelligence Operation (Human + AI)  
**Primary objective:** Research + Decision Intelligence  
**Market scope:** Vietnam domestic gold and international gold markets  
**Language:** English  
**Prepared:** 14 December 2026

---

# 1. Executive Summary

Gold Prediction AI is conceived as a **Gold Market Intelligence and Operational Decision System**, not merely a price-prediction application or a conventional software product.

Its purpose is to operate as an AI-enabled gold research desk. It continuously observes domestic and international gold markets, verifies quantitative and qualitative information, interprets market drivers, develops probabilistic forecasts, assesses uncertainty and risk, and converts research findings into transparent decision-support recommendations.

Gold Prediction AI follows a **Hybrid Intelligence Operation**:

- AI agents perform most repeatable research and analytical work: data collection, source monitoring, information extraction, data-quality checks, market analysis, quantitative modelling, scenario generation, report preparation and performance monitoring.
- Human oversight establishes research priorities, validates material information, reviews assumptions, approves high-impact recommendations, manages exceptions and governs risk.
- Every important output must be traceable to evidence, time-stamped information, explicit assumptions and a documented analytical process.
- Forecasts and recommendations must be evaluated against subsequent outcomes. A plausible explanation is not proof of predictive skill.

The operating cycle is: **Observe → Verify → Interpret → Forecast → Assess Risk → Decide → Review → Learn**

The initial scope covers both:
1. **Vietnam domestic gold:** SJC gold bars, gold rings and relevant domestic retail-market quotations, with explicit attention to local premiums, buy/sell spreads, market liquidity and policy effects.
2. **International gold:** XAU/USD spot market and relevant global market, currency, rates, macroeconomic, investment-flow and geopolitical indicators.

The Gold Prediction AI must not assume that domestic prices move one-for-one with international gold prices. Domestic market structure, exchange rates, local supply-demand conditions, regulation and market interventions can create material differences.

This framework defines the operating model, responsibilities, research standards, procedures, decision controls, performance measures and implementation phases. It does **not** prescribe a final software architecture. Technology should enable the operating model rather than dictate it.

# 2. Project Identity and Operating Philosophy

## 2.1 Project identity

**GoldAI – Gold Market Intelligence & Decision Support Operation**

Research orientation: **A Policy-Aware, Regime-Adaptive and Probabilistic Intelligence Framework for Vietnam and International Gold Markets.**

## 2.2 Vision

Build a disciplined, evidence-based intelligence operation capable of answering five questions:

1. **What is happening?** – What changed in domestic and international gold markets?
2. **Why is it happening?** – Which market, macroeconomic, policy or structural factors plausibly explain the change?
3. **What may happen next?** – What are the expected price paths, ranges and alternative scenarios?
4. **How uncertain and risky is the assessment?** – What could invalidate the forecast or cause a material adverse outcome?
5. **What should be considered?** – What actions or monitoring responses are consistent with the evidence, risk constraints and user's decision context?

## 2.3 Core principles

### Evidence before conclusions
No material market claim should be presented without an identifiable source, observation time, publication time where relevant, and confidence assessment.

### Separate facts, interpretations and forecasts
Every research output must distinguish:
- Verified facts.
- Unverified or developing information.
- Analytical interpretations.
- Model outputs.
- Scenario assumptions.
- Recommendations.

### Point-in-time integrity
Information must be used according to when it became available, not merely the date to which it refers. Historical analysis must not use information that was unavailable at the simulated decision time.

### Domestic and international market separation
Maintain separate price series, market calendars, quotation conventions, units, currencies and market-specific drivers. Analyse their relationship explicitly rather than assuming equivalence.

### Probabilistic rather than falsely precise forecasting
Forecasts should communicate ranges, quantiles, uncertainty and conditions—not only a single target price.

### Human accountability
AI may draft and recommend. Accountable human oversight remains responsible for material policy interpretation, risk-limit changes and high-impact decisions.

### Controlled autonomy
AI autonomy is permitted for low-risk, reversible, well-tested tasks. High-impact or irreversible actions require approval.

### Continuous evaluation
Every forecast, alert and recommendation should be eligible for later evaluation. Failed forecasts must produce learning, not be silently overwritten.

### Operational simplicity
Start with a reliable, auditable process. Add analytical complexity or technology only when it demonstrably improves decision quality or operational reliability.

# 3. Scope, Objectives and Boundaries

## 3.1 In scope

### Market intelligence
- Domestic gold quotations: SJC gold bars, gold rings and other relevant providers/products.
- International gold prices: XAU/USD spot and eligible futures/reference data where lawful and available.
- Domestic buy price, sell price, bid-ask spread and provider differences.
- USD/VND and relevant currency indicators.
- Domestic premium/discount relative to a consistently defined converted international reference.
- Trading conditions, liquidity indicators and market discontinuities where data is available.

### Macro and fundamental research
- Central-bank policy and communication.
- Interest rates, real yields and government bond yields.
- Inflation and employment indicators.
- US dollar indicators, including DXY or a suitable alternative.
- Risk sentiment and volatility indicators.
- Gold ETF flows, central-bank gold purchases, global supply and demand, and other fundamentals where reliable data is available.
- Geopolitical developments and their potential transmission channels.

### Policy and event intelligence
- Vietnamese legal and regulatory changes affecting gold production, import, trading, supply, distribution or market intervention.
- State Bank of Vietnam announcements and relevant government decisions.
- Changes to licensing, inspection, auction, supply and market-management mechanisms.
- International policy or geopolitical events with material potential impact on gold.
- Effective dates, implementation status, scope and authoritative source documents.

### Quantitative research
- Baseline time-series models.
- Feature engineering and point-in-time datasets.
- Market-regime analysis.
- Probabilistic forecasting.
- Domestic premium analysis.
- Backtesting and out-of-sample evaluation.
- Model monitoring and controlled model changes.

### Risk and decision support
- Forecast uncertainty and downside scenarios.
- Policy and event risk.
- Market-regime instability.
- Domestic premium and spread risk.
- Scenario-based decision support.
- Recommendation review and audit trail.

## 3.2 Out of scope unless separately approved

- Autonomous execution of real-money transactions.
- Custody or management of user funds.
- Guaranteed returns or claims of certain price direction.
- Legal opinions presented as a substitute for qualified legal advice.
- Unverified scraping or use of data contrary to provider terms.
- Automated policy interpretation that bypasses human validation for material decisions.
- Treating model output as a personalized investment instruction without understanding the user's circumstances, constraints and applicable requirements.

## 3.3 Initial forecasting horizons

The earlier project concept proposed 7-day and 30-day forecasts. These remain **candidate horizons**, not final operational definitions.

Before implementation, specify:
- Whether the horizon means calendar days or trading/business days.
- The forecast origin and cutoff time.
- The target price definition (for example, provider-specific domestic sell quotation, buy quotation, or a defined reference).
- Whether the forecast is for a point-in-time price, daily path, or horizon-end price.
- How weekends, holidays, missing quotations and market closures are handled.

Do not compare forecasts that use different target definitions or cutoff conventions.

# 4. Hybrid Intelligence Operating Model

## 4.1 Operating structure

GoldAI is organised into seven functional desks. These are operational responsibilities, not necessarily separate teams or software services.

1. Market Intelligence
2. Policy & Event Intelligence
3. Macro & Fundamental Research
4. Quantitative Research & Forecasting
5. Risk Intelligence
6. Decision Management
7. Performance & Learning

Four governance disciplines apply across all desks:
- Data Governance
- Research Governance
- Model Governance
- Operational Governance

## 4.2 Human roles

In an early-stage project, one person may hold multiple roles. Responsibilities must still be explicitly assigned.

| Human role | Accountability |
|---|---|
| Research Lead / Desk Owner | Sets research priorities, approves methodology and owns overall research quality |
| Market Analyst | Reviews market observations, quotations, spreads and domestic/international relationships |
| Policy Reviewer | Validates material legal, regulatory and policy information against authoritative sources |
| Macro Research Reviewer | Reviews macroeconomic assumptions and causal interpretations |
| Quantitative Research Owner | Owns modelling methodology, experiments, validation and forecast evaluation |
| Risk Owner | Reviews uncertainty, risk flags, circuit-breaker states and risk-limit exceptions |
| Decision Approver | Approves, rejects or modifies material recommendations |
| Operations / Data Owner | Oversees source registry, data quality, incident handling and audit records |

Role separation is a control objective. Where staffing does not allow separation, use explicit review steps and record the conflict of responsibilities.

## 4.3 AI agent responsibilities

| AI agent / capability | Primary responsibilities | Required output | Human control |
|---|---|---|---|
| Market Monitoring Agent | Collect and compare market quotations and indicators | Market snapshot, anomaly flags | Review source failures and unusual moves |
| Data Quality Agent | Validate freshness, completeness, ranges and consistency | Quality report, quarantine list | Resolve material exceptions |
| Policy Intelligence Agent | Discover, extract and classify policy documents and events | Event record with source evidence | Verify material interpretation and status |
| News & Event Agent | Cluster reports, detect event changes and identify duplicate claims | Event brief and source map | Confirm significance and reliability |
| Macro Research Agent | Track macro releases and summarise transmission channels | Macro dashboard and research note | Review causal assumptions |
| Quant Research Agent | Calculate features, regimes, forecasts and model diagnostics | Forecast package and diagnostics | Approve methodology and model changes |
| Risk Agent | Assess forecast uncertainty, event risk and scenario exposure | Risk assessment and alerts | Own limits and escalations |
| Decision Support Agent | Combine evidence, forecast and risk into options | Decision memo with conditions | Approve material recommendations |
| Performance Agent | Compare forecasts and decisions with outcomes | Scorecards and review reports | Decide corrective actions |
| Research Coordinator Agent | Coordinate tasks, identify missing inputs and prepare desk briefings | Daily/weekly research pack | Set priorities and resolve conflicts |

Agents should not be treated as independent authorities. Each output must identify its inputs, timestamp, version, limitations and review status.

## 4.4 Autonomy and approval matrix

| Activity | Default autonomy | Approval requirement |
|---|---|---|
| Retrieve public data from approved sources | Automatic | Exception review if source changes or fails |
| Validate data and flag anomalies | Automatic | Human resolves material exceptions |
| Summarise news and policy documents | Automatic draft | Human verifies material claims |
| Calculate indicators and features | Automatic after validation | Quant owner approves changes to definitions |
| Generate forecasts | Automatic under approved model version | Human review for abnormal or high-risk conditions |
| Generate scenarios | Automatic draft | Research/risk review for material use |
| Draft recommendation | Automatic draft | Human approval before any consequential use |
| Change model, features or thresholds | Not autonomous by default | Quant owner approval and documented validation |
| Change risk limits | Not autonomous | Risk owner / authorised human approval |
| Execute real-money transaction | Prohibited by default | Requires a separate explicitly approved system and controls |

# 5. Intelligence Requirements

Operational work begins with explicit questions, not with collecting every available dataset.

## 5.1 Core intelligence questions

### Domestic market
- What are the latest observed buy and sell quotations for each monitored product/provider?
- How have domestic prices and spreads changed?
- Is the domestic premium widening or narrowing?
- Are quotations consistent across providers?
- Is there evidence of supply constraints, unusual pricing or market segmentation?
- Are domestic changes explained by international gold, USD/VND, local conditions, policy or a combination?

### International market
- What is the current XAU/USD level and recent trend?
- What changes occurred in nominal and real yields, USD indicators and risk sentiment?
- Which macroeconomic releases or central-bank communications are relevant?
- Are ETF flows, central-bank purchases or supply-demand information consistent with the price move?
- What market regime is currently plausible?

### Policy and events
- What policy or regulatory information has changed?
- Is the information official, proposed, reported, enacted or effective?
- Which market segments and participants are affected?
- What is the expected transmission channel?
- What evidence would confirm or invalidate the initial interpretation?

### Forecast and risk
- What are the forecast distributions at each approved horizon?
- How do forecasts compare with a naive baseline?
- What are the likely and adverse scenarios?
- What is the uncertainty level?
- Which conditions invalidate the forecast?
- Is the model operating outside its validated conditions?

### Decision support
- What decision alternatives are available?
- What evidence supports each alternative?
- What are the costs, spreads, time horizon and downside conditions?
- What new information would change the recommendation?
- Does the recommendation comply with risk and governance rules?

## 5.2 Intelligence requirement record

Every recurring research question should have:
- Requirement ID.
- Question and intended decision use.
- Market/product scope.
- Required data and sources.
- Required update frequency.
- Owner.
- Output format.
- Quality and freshness criteria.
- Escalation threshold.
- Known limitations.

# 6. Market Intelligence Operating Procedure

## 6.1 Purpose

Provide a reliable, time-aligned view of domestic and international gold markets and identify changes that require explanation.

## 6.2 Standard inputs

### Domestic
- SJC quotations, separated by buy and sell side.
- Gold-ring quotations where available.
- Provider identity, product specification and location where relevant.
- Quotation timestamp and collection timestamp.
- Bid-ask spread.
- Provider availability or trading-condition notes where available.

### International
- XAU/USD reference price.
- Relevant futures/reference prices if licensed and reliable.
- USD/VND.
- Relevant USD and rates indicators.
- Market timestamp, timezone and session context.

## 6.3 Standard procedure

1. Retrieve data from approved sources.
2. Preserve the original observation and source metadata.
3. Normalise units, currencies, product names and timestamps without overwriting raw values.
4. Check freshness and completeness.
5. Compare multiple providers where possible.
6. Flag abnormal jumps, stale quotations, crossed prices, implausible values and provider disagreement.
7. Calculate defined market indicators.
8. Compare current observations with prior sessions and relevant benchmarks.
9. Identify changes that need macro, policy or event explanation.
10. Publish a market snapshot with quality status and limitations.

## 6.4 Domestic premium methodology

The domestic premium must be defined consistently.

At minimum, document:
- Domestic product and provider used.
- Domestic buy or sell quotation.
- International reference price and timestamp.
- USD/VND source and timestamp.
- Weight and purity conversion assumptions.
- Currency and unit conversion methodology.
- Treatment of taxes, fees or other costs, if included.
- Whether the result is a simple indicative premium or a fully cost-adjusted comparison.

Do not label a simple conversion as an arbitrage opportunity. Differences in product, purity, access, taxes, supply, regulation, transaction costs and market timing may make direct comparison misleading.

## 6.5 Market snapshot output

Each snapshot should include:
- As-of time and timezone.
- Domestic prices by product/provider and buy/sell side.
- International reference price.
- USD/VND and selected macro indicators.
- Domestic premium and spread, with definitions.
- Change over selected comparison windows.
- Data quality status.
- Material market observations.
- Unresolved anomalies and missing sources.
- Links or identifiers for underlying evidence.

# 7. Policy & Event Intelligence Operating Procedure

## 7.1 Purpose

Identify policy, regulatory and event developments that may alter domestic gold-market structure, supply, demand, pricing, trading conditions or forecast reliability.

## 7.2 Source hierarchy

Prioritise sources in this order, subject to the topic:
1. Official legal documents and government gazettes/databases.
2. Official announcements from competent ministries, regulators and the State Bank of Vietnam.
3. Official statements from relevant central banks and public institutions.
4. Reputable international organisations and primary statistical releases.
5. Established news organisations for discovery and context.
6. Secondary commentary, social media and informal sources as leads only.

A secondary report must not be treated as authoritative proof of a legal or regulatory change.

## 7.3 Event lifecycle

Every material event passes through these statuses:

- **Detected:** An item has been discovered.
- **Extracted:** Relevant details have been captured.
- **Corroborating:** Additional sources or primary documents are being checked.
- **Verified:** The source and material facts have been validated.
- **Assessed:** Potential impact, affected market and confidence have been analysed.
- **Active:** The event is in force or materially unfolding.
- **Expired / Superseded:** The event is no longer active or has been replaced.
- **Rejected:** The item was false, irrelevant or insufficiently supported.

Do not collapse these statuses into a single generic “news alert”.

## 7.4 Required event record

- Event ID and title.
- Event category.
- Original source and source type.
- Publication time.
- Detection time.
- Effective time/date, if applicable.
- Jurisdiction and affected market.
- Exact quoted or linked evidence.
- Event status and lifecycle history.
- Summary of verified facts.
- Interpretation, clearly separated from facts.
- Potential transmission channels.
- Severity and confidence.
- Expected duration and review date.
- Human reviewer and verification timestamp.
- Related forecasts, scenarios and decisions.

## 7.5 Event impact assessment

Assess:
- Source reliability.
- Legal/official status.
- Event severity.
- Event confidence.
- Market affected.
- Supply, demand, liquidity, pricing or access channel.
- Expected timing and duration.
- Whether the event changes the historical relationship between domestic and international prices.
- Whether current model assumptions remain valid.

Do not infer a causal price effect solely because a price move occurred after a news item.

## 7.6 Policy Circuit Breaker

The circuit breaker protects the decision process when market structure or information reliability is compromised.

### Level 0 – NORMAL
- No verified material structural event.
- Normal monitoring and approved analytical processes continue.

### Level 1 – WARNING
- A potentially material event or unusual market condition is detected.
- Increase monitoring frequency.
- Display explicit warnings and uncertainty.
- Restrict high-confidence language and highly decisive recommendations.
- Require review of affected assumptions.

### Level 2 – CIRCUIT BREAKER
- A verified event or structural disruption may invalidate normal model assumptions or decision rules.
- Suspend automated consequential recommendations for the affected market/product.
- Continue displaying verified observations and clearly labelled research scenarios.
- Require human review, model/assumption reassessment and explicit restart approval.

Activation must not be based solely on rumours, a single unverified headline or an AI-generated interpretation.

Record trigger, evidence, affected scope, start time, owner, actions taken, review conditions and deactivation approval.

# 8. Macro & Fundamental Research Procedure

## 8.1 Purpose

Explain the economic and market mechanisms that may influence international gold and domestic gold prices.

## 8.2 Research domains

- Monetary policy expectations and central-bank communication.
- Nominal and real interest rates.
- Inflation and inflation expectations.
- US dollar strength and currency conditions.
- Employment, growth and recession indicators.
- Geopolitical risk and safe-haven demand.
- Investment flows and ETF holdings.
- Central-bank gold demand.
- Jewellery, technology and investment demand.
- Mine production, recycling and supply constraints.
- Domestic exchange-rate and market-policy conditions.

## 8.3 Research discipline

For each material claim:
1. Identify the observation and source.
2. Record publication and availability time.
3. State the proposed transmission mechanism.
4. Distinguish correlation from causation.
5. Identify competing explanations.
6. State what evidence would contradict the thesis.
7. Assess whether the effect is short-term, medium-term or structural.
8. Record confidence and unresolved uncertainty.

## 8.4 Macro research note template

- Research question.
- Executive conclusion.
- Facts and data.
- What changed since the previous review.
- Transmission channels.
- Competing hypotheses.
- Domestic versus international implications.
- Scenario implications.
- Confidence and limitations.
- Indicators to monitor next.
- Sources and timestamps.
- Reviewer and review date.

# 9. Quantitative Research & Forecasting Framework

## 9.1 Purpose

Produce reproducible, probabilistic forecasts and quantify when model outputs are reliable enough to inform decision support.

## 9.2 Research sequence

1. Define target, horizon, forecast origin and evaluation protocol.
2. Establish data provenance and point-in-time availability.
3. Create a simple baseline before advanced modelling.
4. Perform exploratory analysis and stationarity/seasonality checks where relevant.
5. Engineer features using only information available at the forecast origin.
6. Evaluate regime and structural-change hypotheses.
7. Train candidate models using chronological splits.
8. Compare against baselines and relevant alternative models.
9. Evaluate forecast distributions and calibration.
10. Conduct robustness and stress tests.
11. Document limitations and approval status.
12. Monitor performance after release.

## 9.3 Candidate methods

The following are research candidates, not mandatory commitments:
- Naive and seasonal-naive baselines.
- Moving-average and exponential-smoothing methods.
- ARIMA-family or other suitable statistical time-series methods.
- Linear and regularised regression.
- Random Forest and Gradient Boosting.
- LightGBM, including quantile objectives where justified.
- HMM or other regime-detection approaches.
- Conformal calibration for prediction intervals.
- Explainability methods such as feature importance and SHAP, where appropriate.

Model complexity must be justified by out-of-sample improvement, stability, interpretability and operational cost.

## 9.4 Market-regime research

Candidate regimes may include:
- Trending upward.
- Trending downward.
- Range-bound.
- High volatility.
- Low volatility.
- Event-driven or structurally disrupted.

Regimes are analytical estimates, not objective labels known with certainty. Record regime probabilities, transition uncertainty and the evidence supporting classification.

Do not split into separate models for every regime unless sufficient data and controlled experiments demonstrate an improvement.

## 9.5 Probabilistic forecasts

Where data and validation permit, report:
- Q10: lower quantile.
- Q50: median forecast.
- Q90: upper quantile.
- Prediction interval and its empirical coverage.
- Forecast direction probabilities, if calibrated.
- Forecast uncertainty and key drivers.
- Conditions under which the forecast should be treated as invalid.

Check quantile ordering and detect quantile crossing. Do not imply that Q10–Q90 is a guaranteed range.

## 9.6 Separate target definitions

Maintain distinct targets where appropriate:
- International XAU/USD.
- Domestic SJC buy quotation.
- Domestic SJC sell quotation.
- Domestic gold-ring quotations.
- Domestic premium relative to a defined international reference.

A model trained on one target must not be presented as forecasting another target without a validated mapping.

## 9.7 Evaluation

Use chronological train/validation/test design and rolling or walk-forward evaluation where appropriate.

Candidate metrics:
- MAE.
- RMSE.
- sMAPE or MAPE only when mathematically and economically appropriate.
- Directional accuracy.
- Pinball loss.
- Prediction interval coverage.
- Interval width.
- Calibration diagnostics.
- Performance by horizon, market and regime.
- Performance during policy and major event periods.

Compare with simple baselines. Evaluate forecast usefulness after realistic spreads, fees and other transaction costs when studying strategies.

Never select a model solely because it performs best on one historical split or one metric.

## 9.8 Research experiment register

Each experiment must record:
- Hypothesis.
- Baseline.
- Treatment/model variation.
- Dataset and point-in-time rules.
- Evaluation window.
- Metrics.
- Results.
- Robustness checks.
- Limitations.
- Decision: reject, retain, extend or approve for controlled use.

Candidate experiments:
1. Policy-aware versus policy-unaware forecasting.
2. Regime-informed versus non-regime-informed forecasting.
3. Point forecast versus quantile forecast.
4. Calibrated versus uncalibrated prediction intervals.
5. Domestic premium modelling versus direct domestic-price modelling.
6. Model performance during normal and event-driven periods.

# 10. Risk Intelligence Framework

## 10.1 Purpose

Determine whether the current evidence and forecast are sufficiently reliable for a recommendation, and identify conditions requiring caution, escalation or suspension.

## 10.2 Risk dimensions

- Forecast uncertainty.
- Historical and current volatility.
- Market-regime uncertainty.
- Domestic premium risk.
- Buy/sell spread and transaction-cost risk.
- Liquidity and quotation reliability.
- Policy and regulatory risk.
- Geopolitical and macro event risk.
- Data-quality and source outage risk.
- Model drift and structural-break risk.
- Operational and automation risk.

## 10.3 Risk assessment output

Every material assessment should state:
- Risk category.
- Severity.
- Likelihood or confidence, where measurable.
- Potential impact.
- Affected market/product/horizon.
- Evidence.
- Mitigating controls.
- Trigger for escalation.
- Owner.
- Review time.

## 10.4 Risk levels

A simple initial classification may be used:
- **LOW:** Conditions remain within validated operating assumptions.
- **MODERATE:** Material uncertainty exists; recommendations require qualification and closer monitoring.
- **HIGH:** Significant uncertainty, event risk or model/data concern; consequential recommendations should be restricted pending review.
- **CRITICAL:** Normal decision process is unreliable or compromised; activate the relevant circuit breaker and suspend affected automated recommendations.

Thresholds must be calibrated from evidence and approved by the Risk Owner. Do not invent numeric thresholds before sufficient historical analysis.

## 10.5 Conditions that invalidate a forecast

Examples include:
- A verified policy change that alters market structure.
- A major data-source failure or stale target quotation.
- A structural break outside the model's validated range.
- A material change in domestic premium or market access.
- A volatility or regime condition not represented in validation data.
- A feature or input that is unavailable at forecast time.
- A model version, data definition or target definition mismatch.

A forecast should be withdrawn, downgraded or labelled invalid when its assumptions no longer hold.

# 11. Decision Management Framework

## 11.1 Purpose

Translate research into transparent decision support without confusing a model forecast with an instruction to trade.

## 11.2 Decision states

Candidate states:
- **ACCUMULATE:** Conditions may support gradual accumulation under defined constraints.
- **HOLD:** Existing exposure may be maintained subject to review conditions.
- **WAIT:** Evidence is insufficient or the expected risk/reward is not compelling.
- **CAUTION:** Material uncertainty or elevated risk requires restraint.
- **AVOID:** The assessed action is inconsistent with current risk conditions or the defined strategy.

These labels are research outputs, not guarantees or personalised financial advice.

## 11.3 Required decision memo

Every recommendation must include:
1. Decision question and user/portfolio context, if supplied.
2. Market and product being assessed.
3. As-of time.
4. Verified evidence.
5. Relevant policy/event status.
6. Macro and fundamental interpretation.
7. Forecast horizon and target definition.
8. Q10/Q50/Q90 or other uncertainty representation, where available.
9. Market regime and confidence.
10. Risk level and key downside scenarios.
11. Transaction costs, buy/sell spread and holding-period considerations.
12. Alternatives considered.
13. Conditions that would change the recommendation.
14. Required monitoring and review time.
15. AI-generated sections and human reviewer/approver.
16. Clear limitations and disclaimer.

## 11.4 Decision gates

A recommendation cannot proceed to approved status if:
- Material source data is stale or unverified.
- A relevant policy event remains unresolved.
- A circuit breaker is active for the affected scope.
- Forecast validation is inadequate for the stated use.
- Risk assessment is missing.
- Target, horizon or product definition is ambiguous.
- Required human approval has not been recorded.

## 11.5 Decision lifecycle

**Draft → Evidence Check → Risk Review → Human Approval → Active Monitoring → Closed → Post-Decision Review**

Record rejected and modified recommendations as well as approved ones. This prevents survivorship bias in later performance analysis.

# 12. Performance Review & Learning

## 12.1 Purpose

Measure whether GoldAI improves the quality, timeliness, reliability and usefulness of research and decision support.

## 12.2 Performance dimensions

### Data operations
- Source availability.
- Data freshness.
- Completeness.
- Validation failure rate.
- Duplicate and anomaly rate.
- Time to detect and resolve incidents.

### Intelligence quality
- Percentage of material claims with traceable sources.
- Policy-event verification time.
- False-alert rate.
- Missed material-event rate.
- Analyst review and correction rate.

### Forecast quality
- MAE/RMSE and relevant scale-aware metrics.
- Directional accuracy.
- Pinball loss.
- Prediction interval coverage and width.
- Performance by horizon, market and regime.
- Performance during policy/event periods.
- Forecast degradation and drift.

### Decision quality
- Recommendation completeness.
- Approval/rejection/modification rates.
- Decision-rule compliance.
- Outcome versus stated scenario.
- Drawdown and transaction-cost-aware strategy results, where backtested.
- Frequency and causes of invalidated recommendations.

### Operational efficiency
- Time from event detection to verified briefing.
- Time from market close/data availability to research pack.
- Human review workload.
- Rework rate.
- Incident resolution time.

## 12.3 Review cadence

### Daily
- Review data freshness and source health.
- Review domestic and international market snapshot.
- Review material policy/news events.
- Review current forecasts and risk flags.
- Record unresolved exceptions.

### Weekly
- Review market regime and forecast changes.
- Review macro and policy developments.
- Compare recent forecasts with observed outcomes where the horizon has matured.
- Review active recommendations and their conditions.
- Identify research questions for the next week.

### Monthly
- Evaluate model performance by target, horizon and regime.
- Review data-source reliability and costs.
- Review policy-event detection quality.
- Review decision and risk-control effectiveness.
- Approve or reject methodology changes.
- Update operating procedures and research priorities.

### Quarterly
- Review the overall operating model.
- Reassess market scope and intelligence requirements.
- Conduct model and operational governance review.
- Review access, security, data licensing and retention.
- Decide which capabilities should be added, simplified or retired.

## 12.4 Learning loop

For each material miss or incident:
1. Describe what was expected.
2. Record what actually happened.
3. Identify whether the cause was data, source, interpretation, model, regime, policy, risk or execution assumption.
4. Separate avoidable process failure from inherent market uncertainty.
5. Define corrective action and owner.
6. Test the proposed change against historical or prospective evidence.
7. Record whether the change improved performance.
8. Update the relevant procedure or model documentation.

Do not change a model or threshold merely to explain one disappointing observation.

# 13. Data Governance and Evidence Standards

## 13.1 Source registry

Maintain a registry for every source:
- Source ID and name.
- Provider and official URL/reference.
- Data or document type.
- Market/jurisdiction.
- Update frequency.
- Timezone and timestamp convention.
- Access method and licensing constraints.
- Reliability tier.
- Known limitations.
- Owner.
- Last successful retrieval.
- Fallback source.
- Change history.

## 13.2 Data layers

A conceptual data lifecycle may use:
- **Raw:** Original observations/documents retained as received.
- **Validated:** Records that passed defined quality checks.
- **Standardised:** Normalised units, timestamps, names and conventions.
- **Research-ready:** Features and datasets approved for analytical use.
- **Published:** Data or derived outputs released to reports and decision processes.

Retain lineage between every derived value and its source records.

## 13.3 Point-in-time data rules

Store, where applicable:
- Observation/event time.
- Publication time.
- First-seen/collection time.
- Available-at time.
- Effective time.
- Revision time.
- Ingestion time.

Backtests must use the information available at the simulated decision time. Revised macroeconomic data must not silently replace the original release in historical simulations.

## 13.4 Data-quality dimensions

- Completeness.
- Validity.
- Accuracy, to the extent independently verifiable.
- Consistency.
- Timeliness.
- Uniqueness.
- Provenance.
- Revision transparency.

A failed quality check should create a visible exception, not silently substitute a plausible value.

# 14. Research Governance and Documentation

## 14.1 Research standards

Every substantial research output must:
- State its question and intended use.
- Distinguish evidence from interpretation.
- Identify alternative explanations.
- Disclose data limitations.
- State confidence and uncertainty.
- Be reproducible from recorded inputs and methodology.
- Include a reviewer for material conclusions.

## 14.2 Research artefacts

Maintain:
- Daily market brief.
- Weekly market outlook.
- Macro research note.
- Policy/event register.
- Quantitative experiment register.
- Forecast archive.
- Risk assessment log.
- Decision memo archive.
- Model card and validation report.
- Incident and exception log.
- Monthly performance report.
- Change log for methodologies and procedures.

## 14.3 Versioning

Version:
- Data definitions.
- Feature definitions.
- Model code and parameters.
- Forecast target definitions.
- Evaluation protocols.
- Risk thresholds.
- SOPs and decision rules.

A published forecast must be reproducible using the model version, data snapshot and configuration recorded at publication time.

# 15. Operational Governance, Escalation and Incidents

## 15.1 Escalation triggers

Escalate when:
- A primary data source fails or materially changes its format.
- Domestic quotations are inconsistent or implausible.
- A material policy document is detected.
- An event may change market structure.
- A forecast falls outside validated operating conditions.
- Model or data drift exceeds approved thresholds.
- A circuit breaker may be required.
- An AI agent produces unsupported claims or conflicting outputs.
- A recommendation breaches a decision gate.
- An unauthorised action or data-access incident occurs.

## 15.2 Incident severity

- **SEV-1 Critical:** Decision process compromised, material misinformation, unauthorised consequential action, or major data integrity failure. Suspend affected automation and escalate immediately.
- **SEV-2 High:** Important source/model/policy issue affecting a market or forecast. Restrict affected outputs and require prompt review.
- **SEV-3 Moderate:** Limited data or process issue with manageable impact. Track and resolve within the operational review window.
- **SEV-4 Low:** Cosmetic, documentation or non-material issue. Record and resolve through routine maintenance.

## 15.3 Incident record

- Incident ID.
- Detection time and reporter/agent.
- Affected process, source, market and outputs.
- Severity and rationale.
- Evidence and timeline.
- Containment action.
- Human owner.
- Root-cause analysis.
- Corrective and preventive action.
- Restart approval, if applicable.
- Closure and lessons learned.

# 16. Standard Operational Deliverables

| Deliverable | Frequency | Owner | Minimum content |
|---|---|---|---|
| Market Snapshot | Daily / as needed | Market Intelligence | Prices, spreads, premium, changes, data status |
| Policy & Event Brief | Event-driven | Policy Intelligence | Verified facts, status, impact, confidence |
| Macro Monitor | Daily/weekly | Macro Research | Releases, rates, USD, transmission channels |
| Forecast Pack | Approved forecast cycle | Quant Research | Targets, horizons, quantiles, regime, diagnostics |
| Risk Bulletin | Daily/event-driven | Risk Intelligence | Risk levels, triggers, limitations, actions |
| Decision Memo | As needed | Decision Management | Evidence, alternatives, forecast, risk, approval |
| Weekly Outlook | Weekly | Research Lead | Integrated market view and scenarios |
| Model Scorecard | Monthly | Quant Research | Metrics, calibration, drift, regime performance |
| Operational Review | Monthly | Operations Owner | Incidents, data quality, workload, improvements |

# 17. Technology Enablement Principles

Technology is an enabler of the operational model, not the starting point.

## 17.1 Build only what operations require

Before selecting or implementing a tool, identify:
- Which operational activity it supports.
- What input and output it handles.
- Who owns it.
- What control or audit requirement applies.
- What failure mode exists.
- Whether a simpler manual or existing tool is sufficient.

## 17.2 Technology capability areas

Potential capabilities include:
- Approved data acquisition and source monitoring.
- Raw document and observation archive.
- Data validation and standardisation.
- Research notebooks and reproducible analysis.
- Forecasting and evaluation environment.
- Policy/event extraction and evidence tracking.
- Report generation and decision logging.
- Model/version monitoring.
- Access control, backup and audit logging.

These are capability requirements, not a commitment to a specific architecture or technology stack.

## 17.3 AI agent controls

- Use approved tools and sources only.
- Preserve citations and source metadata.
- Do not fabricate missing data.
- Mark uncertainty and extraction confidence.
- Separate extraction from verification.
- Require human review for material policy interpretations.
- Prevent agents from changing production models, risk limits or decision rules without approval.
- Log prompts, model versions, tool calls and material outputs where feasible and appropriate.
- Provide fallback behaviour when sources or models are unavailable.

# 18. Implementation Roadmap

The roadmap prioritises operating capability before software complexity.

## Phase 0 – Operational Foundation

**Objective:** Establish what GoldAI does, for whom, under whose authority and according to which standards.

Steps:
1. Approve the Hybrid Intelligence Operation model.
2. Confirm Research + Decision Intelligence as the primary objective.
3. Confirm both domestic and international gold markets as scope.
4. Define monitored products and target price conventions.
5. Assign human roles and AI agent responsibilities.
6. Approve autonomy and human-approval boundaries.
7. Define core intelligence questions.
8. Create the initial source registry template.
9. Define evidence, timestamp and confidence standards.
10. Approve daily, weekly and monthly operating cadences.
11. Create templates for market snapshots, event briefs, forecast packs, risk bulletins and decision memos.
12. Record unresolved assumptions and decisions.

**Exit criteria:**
- Operating model approved.
- Roles and approval gates assigned.
- Market scope and initial targets documented.
- Required operational artefacts defined.
- No unresolved ambiguity that would invalidate the next phase.

## Phase 1 – Intelligence Foundation

**Objective:** Establish trustworthy market and policy observation.

Steps:
1. Build the source registry for domestic gold, international gold, FX, macro and policy.
2. Assess source authority, availability, licensing and reliability.
3. Define timestamp and point-in-time rules.
4. Collect and preserve raw observations and documents.
5. Define validation and exception procedures.
6. Create domestic/international market snapshots.
7. Define and calculate the domestic premium transparently.
8. Build the policy/event lifecycle and verification checklist.
9. Establish a manual review process for material events.
10. Measure source completeness, freshness and failure rates.

**Exit criteria:**
- Repeatable market snapshot can be produced.
- Sources and timestamps are traceable.
- Data-quality failures are visible.
- Material policy events have a documented verification path.

## Phase 2 – Research & Forecasting

**Objective:** Develop reproducible market analysis and validated forecasts.

Steps:
1. Define each forecast target and horizon precisely.
2. Establish point-in-time historical datasets.
3. Analyse domestic and international markets separately.
4. Establish naive and statistical baselines.
5. Develop macro, market and domestic-premium features.
6. Define regime hypotheses and test whether regime information adds value.
7. Train candidate forecasting models.
8. Produce quantile forecasts where justified.
9. Conduct walk-forward and out-of-sample evaluation.
10. Evaluate performance by horizon, market, regime and event period.
11. Document model limitations and approval conditions.
12. Archive forecasts for prospective evaluation.

**Exit criteria:**
- Forecasts are reproducible.
- Baselines and evaluation protocol exist.
- No leakage is identified in the approved test process.
- Performance and uncertainty are documented.
- Model use is restricted to validated conditions.

## Phase 3 – Risk & Decision Operations

**Objective:** Convert intelligence into controlled, auditable decision support.

Steps:
1. Define risk categories and qualitative levels.
2. Calibrate thresholds only when sufficient evidence exists.
3. Define policy circuit-breaker triggers and restart approval.
4. Define recommendation states and decision gates.
5. Create the decision memo and approval workflow.
6. Include spreads, transaction costs and holding period in relevant analysis.
7. Test scenarios and invalidation conditions.
8. Record accepted, rejected and modified recommendations.
9. Conduct retrospective reviews.
10. Verify that no unapproved real-money execution is possible.

**Exit criteria:**
- Risk review is mandatory for material recommendations.
- Circuit-breaker procedure is tested.
- Decision records are complete and auditable.
- Human approval boundaries are enforced.

## Phase 4 – Continuous Intelligence

**Objective:** Improve reliability and usefulness through controlled feedback.

Steps:
1. Establish daily, weekly, monthly and quarterly reviews.
2. Publish data-quality and source-health scorecards.
3. Publish forecast and calibration scorecards.
4. Review policy-event detection quality.
5. Analyse decision outcomes without survivorship bias.
6. Detect model/data drift and structural changes.
7. Introduce controlled model updates and rollback procedures.
8. Review agent accuracy and unsupported-output incidents.
9. Improve SOPs based on documented evidence.
10. Reassess whether new technology or automation is justified.

**Exit criteria:**
- Performance is measured prospectively.
- Changes are versioned and validated.
- Operational incidents lead to tracked corrective actions.
- Governance reviews occur on schedule.

# 19. Initial Operating Cadence

## Daily operating cycle

1. Check source availability and data freshness.
2. Produce domestic and international market snapshots.
3. Review price, spread and premium anomalies.
4. Review new policy and event detections.
5. Update macro and market observations.
6. Generate forecasts using approved versions.
7. Assess uncertainty and risk.
8. Prepare a concise daily intelligence brief.
9. Escalate exceptions and record unresolved items.

## Weekly operating cycle

1. Review market regime and cross-market relationships.
2. Review major macro and policy developments.
3. Compare matured forecasts with actual outcomes.
4. Review active scenarios and recommendations.
5. Identify forecast misses and false alerts.
6. Set research priorities for the coming week.

## Monthly operating cycle

1. Review model metrics and calibration.
2. Review performance by market, horizon and regime.
3. Review source reliability and data quality.
4. Review event verification and circuit-breaker decisions.
5. Review recommendation quality and decision discipline.
6. Approve or reject research/model changes.
7. Update operating documentation.

# 20. Key Decisions Still Open

The following must be decided before detailed implementation. Do not silently assume answers.

| ID | Decision | Why it matters | Proposed next action |
|---|---|---|---|
| D-01 | Exact domestic products to monitor | Different products have different pricing and liquidity | Start with SJC bars and selected gold rings; confirm providers |
| D-02 | Domestic price target | Buy and sell prices have different decision meaning | Define separate buy/sell targets |
| D-03 | Forecast horizon convention | Calendar days and trading days differ | Specify forecast origin, cutoff and horizon |
| D-04 | International reference | Spot/futures and provider feeds differ | Select a documented XAU/USD reference |
| D-05 | Domestic premium formula | Conversion assumptions can materially change the result | Approve unit, purity, FX and cost methodology |
| D-06 | Data-source licensing | Access and reuse rights vary | Review terms before automation |
| D-07 | Risk thresholds | Arbitrary limits create false confidence | Calibrate after historical and prospective analysis |
| D-08 | User decision context | Recommendations depend on goals, exposure and time horizon | Define required context and safe defaults |
| D-09 | Human staffing | One person may cover multiple control roles | Assign named role ownership and compensating reviews |
| D-10 | Initial automation scope | Excessive autonomy increases operational risk | Begin with read-only research and draft recommendations |

# 21. Definition of Operational Readiness

GoldAI should not be considered operationally ready merely because a dashboard or forecasting model runs.

Minimum readiness requires:

- Defined operational purpose and scope.
- Approved source registry and evidence standards.
- Reliable, timestamped data with visible quality status.
- Separate domestic and international market definitions.
- Reproducible research and forecast methodology.
- Prospective forecast archive and evaluation.
- Policy-event verification process.
- Risk assessment and circuit-breaker controls.
- Human approval for consequential recommendations.
- Decision and incident audit trails.
- Regular performance and governance reviews.
- Documented limitations and fallback procedures.

# 22. Closing Principle

GoldAI's competitive value should not be measured by the number of AI agents, complexity of the model or visual sophistication of the application.

Its value should be measured by whether it can consistently:

- Observe the right information.
- Verify what is true and when it became known.
- Explain market movements without overstating causality.
- Produce forecasts that are empirically evaluated.
- Recognise uncertainty and changing market structure.
- Prevent weak evidence from becoming an overconfident recommendation.
- Support accountable decisions.
- Learn systematically from outcomes.

**The operational core comes first. Software, agents and models are built to serve that core.**
