<div align="center">

<img src="banner-v2.svg" alt="Sneha — AI & ML | Data Science | Frontend Development" width="100%">

<a href="https://github.com/sneha-tech966"><img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&duration=3000&pause=1200&color=22D3EE&center=true&vCenter=true&width=760&height=40&lines=AI+%26+ML++%7C++Data+Science++%7C++Frontend+Development;Explainable+ML%2C+NLP+and+secure+systems;B.Tech+AI+%26+DS++%C2%B7++Honours+in+Cyber+Security" alt="AI & ML | Data Science | Frontend Development"></a>

<img src="https://img.shields.io/badge/B.TECH-AI%20%26%20DS-8b5cf6?style=for-the-badge&labelColor=111a35" alt="B.TECH AI & DS"> <img src="https://img.shields.io/badge/HONOURS-CYBER%20SECURITY-22d3ee?style=for-the-badge&labelColor=111a35" alt="HONOURS CYBER SECURITY"> <img src="https://img.shields.io/badge/K.%20J.%20SOMAIYA-2028-3b82f6?style=for-the-badge&labelColor=111a35" alt="K. J. SOMAIYA 2028">

<br><br>

<a href="#about"><code>about</code></a> &nbsp;·&nbsp;
<a href="#tech-stack"><code>stack</code></a> &nbsp;·&nbsp;
<a href="#projects"><code>projects</code></a> &nbsp;·&nbsp;
<a href="#github-stats"><code>stats</code></a> &nbsp;·&nbsp;
<a href="#currently-exploring"><code>exploring</code></a> &nbsp;·&nbsp;
<a href="#connect"><code>connect</code></a>

</div>

## About

```yaml
# sneha.config.yaml
name: Sneha
education:
  degree: B.Tech, Artificial Intelligence & Data Science
  honours: Cyber Security
  institution: K. J. Somaiya School of Engineering
  graduating: 2028
location: India

interests:
  - AI / Machine Learning
  - Data Science & Analytics
  - Natural Language Processing
  - Frontend & Web Development
  - Cybersecurity

builds:
  - explainable ML systems, e.g. fraud scoring with SHAP
  - NLP pipelines for ranking and information extraction
  - security-aware applications: auth, audit logs, signed requests
  - offline-first interfaces for safety-critical flows

learning: [ GAN/CTGAN synthetic data, model explainability, secure data pipelines ]
goal: industry-relevant AI and data projects where ML meets security
```

## Tech Stack

<a name="stack"></a>
<img src="h-stack.svg" alt="Tech Stack" width="100%">

<table>
<tr>
<td width="50%" valign="top"><img src="stack-languages.svg" alt="Languages: Python, TypeScript, JavaScript, C, C++, HTML5, CSS3, LaTeX, Bash, PowerShell" width="100%"></td>
<td width="50%" valign="top"><img src="stack-ai-ml.svg" alt="AI and ML: scikit-learn, XGBoost, TensorFlow, PyTorch, OpenCV, SHAP, spaCy, NLTK, Gensim, NetworkX" width="100%"></td>
</tr>
<tr>
<td width="50%" valign="top"><img src="stack-data.svg" alt="Data analytics: pandas, NumPy, Matplotlib, Seaborn, Plotly, SQL, Excel, Google Sheets, Jupyter, Power BI, Tableau, Streamlit" width="100%"></td>
<td width="50%" valign="top"><img src="stack-frontend.svg" alt="Frontend: React, Vite, Tailwind CSS, Recharts" width="100%"></td>
</tr>
<tr>
<td width="50%" valign="top"><img src="stack-backend.svg" alt="Backend and databases: FastAPI, Flask, Node.js, Express, Prisma, PostgreSQL, MySQL, SQLite" width="100%"></td>
<td width="50%" valign="top"><img src="stack-tools.svg" alt="Developer tools: Git, GitHub, Docker, Figma, Canva, Raspberry Pi" width="100%"></td>
</tr>
</table>


## Projects

<table>
<tr>
<td width="50%" valign="top">

#### [ai-payment-fraud-detection](https://github.com/sneha-tech966/ai-payment-fraud-detection)

Scores simulated payments with a Random Forest, explains each decision with SHAP, and wraps the model in layered security controls.

**Problem** &nbsp;Fraud scoring is only useful if decisions are explainable and the system around the model resists abuse.

**Notes** &nbsp;3-class model, role-based access, brute-force lockout, append-only audit log. Macro-F1 0.885 on a held-out *synthetic* test set.

`Python` `Flask` `FastAPI` `scikit-learn` `SHAP` `SQLite`

</td>
<td width="50%" valign="top">

#### [resume-screener-nlp](https://github.com/sneha-tech966/resume-screener-nlp)

Ranks resumes against a job description and flags hidden text and unsupported skill claims that could game a screener.

**Problem** &nbsp;Keyword stuffing and invisible text can inflate a candidate's rank in automated screening.

**Notes** &nbsp;TF-IDF / Word2Vec matching, TextRank, clustering, topic modelling, PDF forensics. Flags are for human review, not verdicts.

`Python` `Streamlit` `spaCy` `NLTK` `Gensim` `PyMuPDF`

</td>
</tr>
<tr>
<td width="50%" valign="top">

#### [secure-heat](https://github.com/sneha-tech966/secure-heat)

AI-assisted security layer between IoT weather stations and forecasting systems: authenticates sensors, verifies signed messages, scores readings.

**Problem** &nbsp;A compromised or spoofed sensor can feed manipulated data into weather forecasts.

**Notes** &nbsp;HMAC-signed requests, replay protection, quarantine of untrusted readings, audit logging. Data and metrics are *synthetic*.

`TypeScript` `React` `Node.js` `PostgreSQL` `FastAPI` `scikit-learn` `Docker`

</td>
<td width="50%" valign="top">

#### [suraksha-setu-maps-sos](https://github.com/sneha-tech966/suraksha-setu-maps-sos)

Offline-first SOS flow for a tourist-safety platform: saved on-device first, auto-syncs on reconnect, surfaces to authorities as an open incident.

**Problem** &nbsp;An emergency alert must not be lost when connectivity drops.

**Notes** &nbsp;Cancelable 5-second trigger, GPS with cached fallback, queued retries, server-side caller identity enforcement.

`TypeScript` `IndexedDB` `Python`

</td>
</tr>
</table>

<details>
<summary><code>more</code> &nbsp;FraudLens (in progress)</summary>

<br>

**[FraudLens](https://github.com/sneha-tech966/FraudLens)**: multi-layered fraud and market-manipulation detection on financial transactions, planned as four modules: Isolation Forest + LOF anomaly detection, DBSCAN temporal patterns, NetworkX graph analysis, and an ensemble risk scorer with SHAP. `Python` `scikit-learn` `pandas` `NetworkX` `SHAP` `Streamlit`

</details>

## GitHub Stats

<table>
<tr>
<td width="50%" valign="top"><img src="https://github-readme-stats.shion.dev/api?username=sneha-tech966&show_icons=true&hide_border=false&include_all_commits=true&count_private=true&bg_color=0b1020&border_color=1e2a4a&title_color=22d3ee&text_color=c9d4f0&icon_color=8b5cf6" alt="GitHub stats for sneha-tech966" width="100%"></td>
<td width="50%" valign="top"><img src="https://github-readme-stats.shion.dev/api/top-langs/?username=sneha-tech966&layout=compact&hide_border=false&bg_color=0b1020&border_color=1e2a4a&title_color=22d3ee&text_color=c9d4f0" alt="Most used languages" width="100%"></td>
</tr>
<tr>
<td colspan="2"><img src="https://streak-stats.demolab.com/?user=sneha-tech966&background=0B1020&stroke=1E2A4A&ring=22D3EE&fire=8B5CF6&currStreakLabel=22D3EE&sideLabels=C9D4F0&currStreakNum=C9D4F0&sideNums=C9D4F0&dates=6B7A9F&hide_border=false" alt="Contribution streak" width="100%"></td>
</tr>
</table>

## Currently Exploring

```text
[~] explainable ML           SHAP for per-decision risk explanations
[~] synthetic data           GAN / CTGAN for imbalanced intrusion detection (research paper)
[~] NLP pipelines            representation, ranking, extraction
[~] secure system design     signed requests, replay protection, audit trails
```

## Connect

<p>
<a href="https://www.linkedin.com/in/sneha-b716362a7/"><img src="https://img.shields.io/badge/LINKEDIN-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
<a href="https://github.com/sneha-tech966"><img src="https://img.shields.io/badge/GITHUB-111a35?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>
<a href="mailto:vsneha7825@gmail.com"><img src="https://img.shields.io/badge/EMAIL-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
</p>
<!-- Portfolio: add a badge here once the URL is confirmed -->
