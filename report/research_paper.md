# Care Transition Efficiency & Placement Outcome Analytics: A Process-Efficiency Analysis of the HHS UAC Program

## 1. Executive Context & Introduction
The Department of Health and Human Services (HHS) Unaccompanied Alien Children (UAC) Program manages the safe transition of unaccompanied children from the custody of Customs and Border Protection (CBP) to long-term care facilities, and eventually to vetted sponsors. This report provides a quantitative process-efficiency analysis of the custody-to-care pipeline spanning **2023-01-12 to 2025-12-21** (720 daily records).

The operational pipeline follows a three-stage sequential structure:
$$\text{Border Apprehension} \xrightarrow{\text{Inflow}} \text{CBP Custody (Holding)} \xrightarrow{\text{Transfers}} \text{HHS Care (Shelter)} \xrightarrow{\text{Discharges}} \text{Sponsor Placement}$$

Maintaining high transition rates at each stage is critical: backlogs in CBP custody raise safety concerns, while prolonged stays in HHS shelters increase federal costs and delay child reunification.

---

## 2. Data Wrangling & Quality Assurance
The raw dataset contains several quality challenges that were resolved during pre-processing:
1. **Trailing Empty Records**: The raw file contained approximately 450 blank rows at the end, which were discarded using `dropna(how='all')` to yield 720 valid reporting rows.
2. **Numeric Cleaning**: Number fields utilized comma-separated thousands (e.g. `"2,484"`), which were stripped of commas and parsed to numeric integers.
3. **Irregular Reporting Schedule**: Reports are not generated strictly daily; significant gaps exist on weekends and holidays. The elapsed time between reports varies from 1 to 10 days, with a mean gap of 1.49 days. To handle this, a `days_elapsed` field was calculated. Operational flows (apprehensions, transfers, and discharges) were normalized by `days_elapsed` for daily rate modeling to prevent artificial spikes.

---

## 3. Methodology & KPI Engineering

### 3.1 Critique of Literal KPI Specifications
The original operational specifications suggested the following formulas:
*   **Literal Transfer Efficiency** = $\frac{\text{Transferred}_t}{\text{CBP Custody}_t}$
*   **Literal Discharge Effectiveness** = $\frac{\text{Discharged}_t}{\text{HHS Care}_t}$

These literal formulations suffer from a **stock-flow mismatch**: they divide a daily flow volume (the numerator) by a point-in-time population stock (the denominator). This causes several mathematical problems:
*   **Unbounded Ratios**: Because they do not model a closed probability pool, these ratios can exceed $100\%$ on days when stock levels are low and flow volumes are high. 
*   **Denominator Vulnerability**: If CBP Custody falls to near-zero, a modest transfer flow will cause the literal efficiency metric to spike to astronomical levels (e.g., $400\%$), which misleads stakeholders into believing the system is operating at high efficiency when it is actually at low volume.
*   **Distorted Trends**: They do not reflect the actual probability of a child being transitioned out of the available pool.

### 3.2 Corrected Pool-Based Metrics
To resolve these issues, we developed **Pool-Based Corrected KPIs** that represent the actual proportion of the *available population pool* that transitioned during the reporting period:

#### Corrected Transfer Efficiency ($TE_{corrected}$)
$$TE_{corrected} = \frac{\text{Transferred}_t}{\text{CBP Custody}_{t-1} + \text{Apprehended}_t}$$
*   **Rationale**: The denominator represents the total pool of children available in CBP custody on day $t$ (those holding from the previous day plus new apprehensions). The ratio is strictly bounded $[0.0, 1.0]$.

#### Corrected Discharge Effectiveness ($DE_{corrected}$)
$$DE_{corrected} = \frac{\text{Discharged}_t}{\text{HHS Care}_{t-1} + \text{Transferred}_t}$$
*   **Rationale**: The denominator represents the total active pool of children in HHS Care on day $t$ (those in care from the previous day plus new transfers in). This bounds the metric between $0\%$ and $100\%$, providing a true transition probability.

### 3.3 Pipeline Throughput
Daily flow metrics are highly volatile. To measure system capacity, we implement a rolling **Pipeline Throughput** over 7-day and 30-day windows:
$$\text{Pipeline Throughput} = \frac{\sum_{i=0}^{W-1} \text{Discharged}_{t-i}}{\sum_{i=0}^{W-1} \text{Apprehended}_{t-i}}$$
Values near $100\%$ represent operational equilibrium. Values $<100\%$ represent active child accumulation within the system, signaling potential bottleneck formation.

---

## 4. Exploratory Data Analysis (EDA) & Statistical Findings

### 4.1 Systemic Stock Regimes
The UAC system underwent three distinct operational phases:
1.  **2023 Surge Period (Aug 2023 – Jan 2024)**: Apprehensions rose sharply, driving CBP custody to averages of 200-300 children. HHS Care surged to peak stocks exceeding 11,000 children.
2.  **2024 Operational Equilibrium (Feb 2024 – Dec 2024)**: System volumes stabilized. HHS Care maintained a stable occupancy in the 6,000–8,000 range.
3.  **2025 Low-Volume Period (Jan 2025 – Dec 2025)**: System stocks collapsed. CBP Custody fell to $<50$ children, and HHS Care dropped to a steady floor of 2,000–2,500 children.

### 4.2 Weekend Slowdown Hypothesis Verification
We conducted Welch's t-tests to evaluate whether government transition processing slows down on weekends (Saturday-Sunday) compared to weekdays:

*   **Transfers (CBP $\to$ HHS)**: 
    *   Weekday Mean: 128.36 | Weekend Mean: 130.06
    *   Test Statistic: $t = -0.177, p = 0.860$ (Statistically Insignificant)
    *   *Finding*: Border transfers are continuous and do not change on weekends.
*   **Discharges (HHS $\to$ Sponsors)**:
    *   Weekday Mean: 166.19 | Weekend Mean: 206.14
    *   Test Statistic: $t = -2.887, p = 0.0044$ (Highly Significant)
    *   *Finding*: Discharges are **significantly higher on weekends**.
    *   *Interpretation*: This invalidates the weekend slowdown hypothesis. Discharges spike on weekends because sponsors (who are typically family members working weekday jobs) are far more available to pick up and receive children on Saturdays and Sundays.

### 4.3 Long-Term Performance Trends
To determine if system efficiency is improving or deteriorating, we regressed the daily corrected discharge effectiveness over time (day index):
*   **Slope**: $-2.10 \times 10^{-5}$ per day ($p = 5.78 \times 10^{-87}$)
*   *Finding*: The discharge effectiveness rate has a highly significant, negative linear trend. Even after controlling for volume drops in 2025, the system's rate of discharging children relative to the available shelter pool has steadily deteriorated.

---

## 5. Systemic Bottleneck & Backlog Analysis
We defined a **Sustained Backlog Window** as a contiguous period of $\ge 14$ days where:
1.  The 14-day change in HHS Care stock is positive ($\text{HHS Care}_t > \text{HHS Care}_{t-14}$).
2.  The 14-day rolling average of corrected discharge effectiveness falls below the historical median ($2.47\%$), indicating that exit velocity is depressed relative to the stock in care.

This algorithm identified **three major historical backlogs**:
1.  **2024 Winter Backlog (Dec 03, 2024 – Dec 22, 2024 | 20 days)**: A short-term seasonal backlog driven by holiday sponsor-vetting delays.
2.  **2025 Spring Backlog (Mar 27, 2025 – Jun 22, 2025 | 88 days)**: A prolonged backlog during a period of rising spring arrivals.
3.  **2025 Fall Backlog (Sep 01, 2025 – Dec 21, 2025 | 112 days)**: An extended backlog at the end of the time series, showing that despite low overall volumes, exit placements failed to keep pace with minor inflow fluctuations.

---

## 6. Strategic Recommendations

1.  **Weekend Placement Optimization**: Since sponsor availability surges on weekends, HHS should align case management and placement staff schedules to peak on Friday, Saturday, and Sunday, ensuring paperwork is pre-cleared for weekend releases.
2.  **Dynamic Capacity Allocation**: The dashboard's 14-day rolling backlog flag should be used as an early-warning indicator. If the flag remains active for 7 consecutive days, HHS should pause standard placement office rotations and deploy temporary case workers to bottlenecked shelters.
3.  **Corrected KPI Monitoring**: Policymakers should retire literal ratio metrics (flows/stock) and pivot to pool-based KPIs in official reporting. Using literal ratios during low-volume periods (such as mid-2025) creates a false sense of operational efficiency, masking a true decline in daily transition probability.
