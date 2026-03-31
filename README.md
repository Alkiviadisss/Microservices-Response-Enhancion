# Cloud Latency & Microservices Response Enhancion

> A statistical analysis and machine learning pipeline for diagnosing microservice latency, comparing network configurations, and quantifying the business cost of slow requests.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-regression-F7931E?style=flat&logo=scikit-learn&logoColor=white)
![scipy](https://img.shields.io/badge/scipy-Mann--Whitney%20U-8CAAE6?style=flat&logo=scipy&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-inference-4B8BBE?style=flat)
![License](https://img.shields.io/badge/license-MIT-green?style=flat)

---

## Table of Contents

- [Overview](#overview)
- [Results](#results)
- [Dataset](#dataset)
- [Requirements](#requirements)
- [Usage](#usage)
- [Pipeline](#pipeline)
- [Hypothesis Testing](#hypothesis-testing)
- [Notes](#notes)

---

## Overview

This project analyzes 350.000 cloud microservice responses latency across two network configurations — **Config X (Old Network)** vs. **Config Y (New Network)** — to determine whether the new configuration delivers significantly lower latency and to quantify the associated cost savings.

The analysis covers the full pipeline:

1. **Data cleaning** — null checks, zero-latency filtering, IQR outlier detection, and P99 clipping
2. **Exploratory analysis** — latency distribution and binary failure classification
3. **Probability analysis** — simple and conditional SLA breach probabilities
4. **Hypothesis testing** — Mann-Whitney U test for non-parametric latency comparison
5. **Confidence intervals** — 95% CI for mean latency per configuration
6. **Regression model** — linear regression of config vs. latency with R² and MAE
7. **Business ROI** — cost impact and savings from switching to New Network

---

## Results

### Latency Comparison

| Metric | Config X (Old) | Config Y (New) |
|---|---|---|
| 95% CI — mean latency | [75.59 – 75.96] ms | [53.56 – 53.77] ms |
| Average response time | ≈ 76ms | ≈ 54ms |
| Improvement | — | **~29% faster** |

### Probability Analysis

| Metric | Value |
|---|---|
| General SLA breach probability (latency > 150ms) | **3.10%** |
| Conditional failure rate given slow request (> 200ms) | **3.14%** |

> Roughly 3 out of every 100 requests exceed the 150ms SLA threshold. When a request is already very slow (> 200ms), there is a 3.14% chance it will also return a non-200 status.

### Regression Model

| Metric | Value |
|---|---|
| R² (model accuracy) | **0.1074** |
| Mean Absolute Error (MAE) | **23.52 ms** |

> Network choice alone explains ~11% of latency variation — a meaningful signal given that server load, geography, and payload size also contribute. The model confirms a clear downward trend in latency when switching to Config Y.

### Business ROI

| Metric | Value |
|---|---|
| Cost per SLA breach | $0.01 |
| SLA breach cost reduction | **93.05%** |
| Total saved per dataset snapshot | **$94.41** |

> Scaled to daily production traffic, savings multiply significantly. SLA breach penalty costs are nearly eliminated under Config Y.

### Recommendation

> **Migrate all production microservices to Config Y.** The analysis proves three things: (1) the new network is significantly faster, (2) the improvement is statistically validated — not a coincidence, and (3) it cuts SLA breach costs by 93%. This is a low-risk, high-reward infrastructure change.

---

## Dataset

Place `cloud_latency_large.csv` in the same directory as the script. The file should contain the following columns:

| Column | Type | Values | Description |
|---|---|---|---|
| `timestamp` | `str` / `datetime` | ISO 8601 | Time the request was recorded |
| `latency_ms` | `float` | > 0 | Response time in milliseconds |
| `config` | `str` | `X` · `Y` | Network configuration used |
| `status` | `int` | e.g. `200`, `500` | HTTP response status code |
| `payload_size_kb` | `float` | > 0 | Size of the request payload in KB |

---

## Requirements

Install all dependencies with:

```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn scikit-learn
```

```
pandas
numpy
scipy
statsmodels
matplotlib
seaborn
scikit-learn
```

---

## Usage

```bash
python "CloudLatency-Microservices-Response-Enhancion.py"
```

> Make sure `cloud_latency_large.csv` is in the same working directory before running.

---

## Pipeline

### 1 · Data Cleaning

- Counts null values and duplicate rows
- Flags and counts zero or negative latency readings
- Detects outliers using the **IQR method** (1.5× fence)
- Caps latency at the **99th percentile (P99)** to reduce the influence of extreme tail values
- Parses `timestamp` to `datetime`
- Creates a binary column `latency_ms_bin`: `1` if latency > 150ms (slow), `0` otherwise

### 2 · Exploratory Data Analysis

- Prints `head()`, `shape()`, and `describe()` for a quick data overview
- Histogram of `latency_ms` distribution
- Bar chart of binary load outcome (on time vs. failed to load)

### 3 · Probability Analysis

**Simple probability** — percentage of requests that exceed the 150ms SLA threshold:

```
P(breach) = count(latency > 150ms) / total requests × 100  →  3.10%
```

**Conditional probability** — probability of a non-200 status *given* the request was slow (> 200ms):

```
P(status ≠ 200 | latency > 200ms) = count(slow AND failed) / count(slow) × 100  →  3.14%
```

### 4 · Hypothesis Testing

A non-parametric **Mann-Whitney U test** compares latency distributions between Config X and Config Y without assuming normality.

### 5 · Confidence Intervals

Computes **95% confidence intervals** for mean latency in each configuration:

```
CI = mean ± 1.96 × (std / √n)

Config X:  [75.59 – 75.96] ms
Config Y:  [53.56 – 53.77] ms
```

### 6 · Regression Model

Encodes `config` numerically (`X = 0`, `Y = 1`) and fits a **linear regression** to estimate the latency impact of switching configurations:

```
R²  = 0.1074   (network choice explains ~11% of latency variance)
MAE = 23.52 ms (average prediction error)
```

### 7 · Business ROI Analysis

Calculates the financial cost of slow requests (> 150ms threshold) at **$0.01 per SLA breach**, then computes:

```
Saved Cost = Cost(Config X breaches) − Cost(Config Y breaches)
ROI (%)    = Saved Cost / Cost(Config X breaches) × 100

Result:  $94.41 saved · 93.05% cost reduction per dataset snapshot
```

---

## Hypothesis Testing

| | |
|---|---|
| **H₀** | There is no latency difference between Config X and Config Y |
| **H₁** | Config Y produces lower latency than Config X |
| **Test** | One-sided Mann-Whitney U test (`alternative='less'`) |
| **Significance level** | α = 0.05 |
| **Result** | **Reject H₀ — p-value < 0.05. Config Y is statistically faster.** |

The Mann-Whitney U test is chosen over a standard t-test because latency distributions are typically right-skewed and non-normal.

---

## Notes

**P99 clipping** — Latency is capped at the 99th percentile before analysis. This preserves the bulk of the distribution while preventing extreme outliers from distorting means, CIs, and the regression fit.

**Mann-Whitney U test** — Selected over a two-sample t-test because cloud latency distributions are rarely normal. The U test compares ranks rather than means, making it robust to skew and outliers.

**Regression caveat** — Config is a binary variable, so the linear regression measures the average latency delta between configurations. An R² of 0.1074 is expected; the model estimates effect size rather than predicting individual requests.

**Cost model** — The ROI calculation uses a fixed cost of `$0.01` per SLA breach (latency > 150ms). Update this value in the script to reflect your actual penalty rate or infrastructure cost per failed call.

---

## Project Structure

```
.
├── cloud_latency_large.csv                               # Dataset
└── CloudLatency-Microservices-Response-Enhancion.py      # Main analysis script
└── Network_Migration_Analysis.pptx                       # Presentation Report
└── README.md
```
