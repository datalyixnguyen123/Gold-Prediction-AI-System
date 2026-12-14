
#  Project Scope & Requirements

**Document Type:** Project Scope & Requirements  
**Project:** Gold Prediction AI System – Gold Market Intelligence & Decision Support System  
**Version:** 1.0  
**Status:** Proposed – Pre-Implementation  
**MVP Focus:** Research & Decision Support  
**Operating Model:** Hybrid Intelligence Operation (Human + AI)

---

## 1. Project Purpose

The system aims to establish an AI-assisted gold market research and decision-support operation that transforms fragmented market information into structured, evidence-based intelligence.

The MVP focuses on understanding market conditions, identifying factors influencing gold prices, monitoring policy and economic developments, assessing uncertainty, and supporting informed decisions.Rather than functioning as a standalone price-prediction application, the system operates as a research desk where AI supports information processing and analytical activities while humans retain responsibility for verification, risk assessment, and consequential decisions.

## 2. MVP Objectives

The MVP has four primary objectives.

**Market Intelligence:** Establish a reliable and continuously updated understanding of Vietnam's domestic gold market and international gold market, including prices, spreads, premiums, and relevant market developments.

**Research & Interpretation:** Identify and analyse the economic, financial, geopolitical, and regulatory factors that may influence gold prices. Distinguish verified facts from interpretations and competing explanations.

**Risk Intelligence:** Identify market uncertainty, abnormal conditions, policy developments, data limitations, and potential structural changes that may invalidate existing assumptions.

**Decision Support:** Convert research findings into transparent decision-support reports containing evidence, scenarios, risks, alternatives, and conditions for reassessment.


## 3. MVP Scope

### 3.1 Domestic Gold Market

The domestic research scope covers SJC gold bars and selected gold-ring products.

The system will monitor buy and sell quotations, provider differences, bid-ask spreads, domestic premiums relative to international gold references, and relevant supply-demand or market-policy developments.

Domestic prices must be analysed independently because local supply, regulation, exchange rates, market access, and pricing mechanisms may create substantial differences from international gold prices.

### 3.2 International Gold Market

The international research scope focuses on XAU/USD and the economic and financial variables influencing gold.

Relevant research areas include US dollar movements, nominal and real interest rates, inflation, employment, central-bank policy, investment flows, central-bank gold demand, global supply and demand, and geopolitical developments.

### 3.3 Cross-Market Analysis

The system will investigate the relationship between domestic and international gold prices, including the influence of USD/VND and domestic premiums. The objective is to explain when domestic prices follow international movements and when local market conditions cause deviations.

Direct equivalence between domestic and international prices must never be assumed without a documented conversion methodology.

## 4. Intelligence Requirements

The system must be able to answer the following core research questions.

### Market Intelligence

What is happening in the domestic and international gold markets? How have prices, spreads, premiums, and market conditions changed? Are there unusual movements or inconsistencies between data providers?

### Macro & Fundamental Research

Which macroeconomic and financial factors are influencing gold prices? What are the relevant transmission channels? Are observed price movements consistent with changes in the USD, real yields, inflation expectations, monetary policy, or investment demand?

### Policy & Event Intelligence

Have any new legal, regulatory, monetary, or geopolitical developments emerged? Are they officially verified, proposed, enacted, or effective? Which market segments may be affected, and could the event change existing market assumptions?

### Quantitative Research

What market trends and regimes are plausible? What do historical data and quantitative indicators suggest? Are available forecasting methods sufficiently reliable to contribute to the decision process?

### Risk Intelligence

How uncertain is the current assessment? What conditions could invalidate the analysis or forecast? Are data quality, market structure, policy developments, or model limitations creating additional risk?

### Decision Support

What decision alternatives are consistent with the available evidence? What are their potential benefits, risks, costs, and invalidation conditions? What additional information would change the assessment?

## 5. Core Operating Workflow

The system follows the operating cycle established in the Operational Framework:

**Observe → Verify → Interpret → Forecast → Assess Risk → Decide → Review → Learn**

The workflow starts with collecting market observations, economic indicators, news, and policy information from approved sources.

Collected information is checked for source reliability, completeness, freshness, and consistency. Material policy and event information must be verified against authoritative sources before being used in consequential analysis.

The research process then interprets market developments, identifies potential transmission mechanisms, evaluates competing explanations, and develops relevant scenarios.

Quantitative forecasts may be incorporated when their targets, horizons, data availability, and validation procedures are clearly defined. Forecasts must not override contradictory evidence or unresolved risk conditions.

Finally, the system prepares decision-support outputs for human review. Approved decisions and subsequent market outcomes are recorded to support performance evaluation and continuous improvement.

## 6. MVP Functional Capabilities

The MVP is organised around the following operational capabilities.

**Market Monitoring:** Collect and organise domestic and international gold quotations, exchange rates, spreads, premiums, and selected market indicators.

**Data Quality & Evidence Verification:** Check source reliability, timestamps, completeness, consistency, and provenance. Preserve original observations and flag unresolved data issues.

**Policy & Event Monitoring:** Detect, classify, and track material policy, regulatory, macroeconomic, and geopolitical developments through a documented verification lifecycle.

**Market Research:** Produce structured analysis of market movements, economic conditions, potential drivers, competing explanations, and domestic/international relationships.

**Risk Assessment:** Evaluate market uncertainty, policy risks, data limitations, volatility, and conditions that could invalidate research conclusions.

**Decision Support:** Generate structured decision memos containing evidence, scenarios, risk assessments, alternatives, monitoring requirements, and human approval status.

**Performance Review:** Archive research outputs, forecasts, and decisions so that their accuracy, usefulness, and limitations can be evaluated over time.

These capabilities represent the required operating functions. They do not imply that separate AI agents or automated software services have already been implemented.

## 7. Standard MVP Deliverables

### Daily Market Snapshot

A concise overview of domestic and international gold prices, buy/sell quotations, spreads, domestic premiums, selected macro indicators, market changes, and data-quality status.

### Policy & Event Brief

A structured summary of material policy, regulatory, macroeconomic, or geopolitical events, including verified facts, source authority, effective status, potential transmission channels, and confidence.

### Market Research Note

An analytical report explaining important market movements, relevant economic factors, competing hypotheses, domestic and international implications, and indicators to monitor.

### Risk Bulletin

An assessment of current market, policy, data, and forecast risks, including potential invalidation conditions and escalation requirements.

### Decision Memo

A decision-support document combining market evidence, research conclusions, scenarios, uncertainty, risk, alternatives, transaction costs, and conditions for reassessment.

### Weekly Market Outlook

An integrated review of market conditions, policy developments, macroeconomic factors, plausible scenarios, and research priorities for the coming week.

Forecast packages and quantitative scorecards will be introduced when the forecasting methodology and data have passed the required validation process.

## 8. Human–AI Responsibilities

The system follows a Human + AI operating model. AI is responsible for repeatable and assistive activities such as data collection, information extraction, source comparison, indicator calculation, research drafting, scenario generation, report preparation, and performance monitoring.

Human operators remain responsible for research priorities, material information verification, policy interpretation, methodology approval, risk governance, and consequential decisions.

For the initial MVP, a single project owner may perform multiple operational roles. However, each responsibility and approval step must remain explicit and documented.

AI-generated conclusions must not be presented as verified facts without supporting evidence.

## 9. Evidence and Data Requirements

All material research outputs must be traceable to their underlying sources.

Each data record should preserve relevant observation, publication, collection, availability, effective, revision, and ingestion timestamps where applicable. The system must distinguish verified facts, developing or unverified information, analytical interpretations, model outputs, scenario assumptions, and recommendations.

Sources should prioritise official government and regulatory documents, the State Bank of Vietnam, central banks, official statistical releases, reputable international organisations, and established news providers.

Secondary commentary and social media may support event discovery but must not independently establish material policy facts. Data licensing, access conditions, source reliability, and fallback procedures must be reviewed before automated collection is introduced.

## 10. Risk and Decision Governance

The MVP is designed for decision support rather than autonomous trading. Every material recommendation must identify its market and product, assessment timestamp, evidence, policy status, analytical assumptions, forecast horizon where applicable, risk level, downside scenarios, alternatives, and reassessment conditions.

A recommendation must not receive approved status when important data is stale or unverified, relevant policy events remain unresolved, a circuit breaker is active, risk assessment is missing, forecast validation is inadequate for the intended use, or required human approval has not been recorded.

The Policy Circuit Breaker has three operating states: NORMAL, WARNING, and CIRCUIT BREAKER. A verified structural disruption may require suspension of automated consequential recommendations for the affected market or product until human review and explicit restart approval.

No autonomous real-money transaction execution is included in the MVP.

## 11. MVP Boundaries

The MVP will prioritise reliable research and decision workflows over advanced automation.

It does not require a large multi-agent architecture, complex deep-learning models, fully automated trading, guaranteed price predictions, or a sophisticated user-facing dashboard.

Advanced forecasting, additional market products, broader data integrations, and increased automation may be introduced after the core intelligence operation demonstrates reliable performance.

The previously discussed 7-day and 30-day forecasting horizons remain candidates. Their definitions and target quotations must be approved before implementation.

## 12. MVP Success Criteria

The MVP can be considered operationally successful when it can repeatedly produce traceable domestic and international market snapshots, verify material policy and event information, explain relevant market developments with evidence and competing hypotheses, identify significant risks and data limitations, and generate decision memos that follow the required human approval process.

Operational performance should be evaluated through source availability, data freshness, completeness, evidence traceability, event verification quality, report timeliness, human correction rates, decision-rule compliance, and the usefulness of research outputs.

Forecasting performance should be measured separately against suitable baselines using chronological or walk-forward evaluation. Forecast accuracy must not be used as a substitute for evaluating the broader research and decision-support operation.

## 13. Implementation Priorities

The first implementation priority is to finalise the operational scope, intelligence requirements, human responsibilities, evidence standards, and report templates.

The second priority is to establish a reliable source registry and repeatable data collection and validation procedures for domestic and international markets.

The third priority is to operationalise market monitoring, policy and event verification, research analysis, and risk reporting.

The fourth priority is to introduce baseline quantitative research and forecasting after the necessary historical data and evaluation standards are available.

The final priority is to integrate research outputs into controlled decision workflows and establish continuous performance reviews.

## 14. Key Decisions Pending

The following decisions remain open and must be resolved before detailed implementation:

- Which domestic gold providers and gold-ring products will be monitored initially?
- Which exact buy and sell quotations will serve as research targets?
- Which international XAU/USD reference source will be used?
- How will domestic premiums be calculated, including weight, purity, exchange-rate, and cost assumptions?
- Which sources are available for reliable historical and real-time data, and under what licensing conditions?
- What forecast horizons and cutoff conventions will be adopted?
- What user or portfolio context is required before generating a decision memo?
- Who owns each human review and approval responsibility?
- Which operational tasks can initially be automated, and which must remain manual?

These decisions must be documented rather than silently assumed.


## 15. Guiding Principle

**The system should first become a reliable research and decision-support operation. Forecasting and automation should be introduced only when they demonstrably improve the quality, consistency, and accountability of its decisions.**