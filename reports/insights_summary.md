# Insights & Executive Summary Report

**Project:** Movie Ratings and Box-Office Analysis (Project 22)  
**Scope:** `4,803` TMDB films (`1916–2017`) cross-referenced with `100,836` MovieLens user ratings (`3,535` matched films).

---

## 1. Twelve Data-Supported Insights

### Insight 1: Ratings Alone Weakly Predict Box-Office Revenue, While Audience Volume Drives It
- Across `3,374` rated films with reported box-office revenue, **TMDB rating vs. revenue** exhibits a weak linear correlation (**Pearson `r = 0.1806`**, **Spearman `rho = 0.1142`**, `p < 0.001`).
- Conversely, **TMDB vote count vs. revenue** shows a strong positive correlation (**Pearson `r = 0.7583`**, **Spearman `rho = 0.7487`**), confirming that mass theatrical reach and cultural awareness—not purely critical acclaim—drive total box-office scale.

### Insight 2: Production Budget Is the Strongest Controllable Driver of Gross Revenue (`r = 0.7054`)
- Among `3,229` films with complete financials, **budget vs. revenue** correlates strongly (**Pearson `r = 0.7054`**, **Spearman `rho = 0.6786`**).
- Meanwhile, **budget vs. audience rating** shows virtually zero linear correlation (**Pearson `r = 0.0036`**, `p = 0.823`; **Spearman `rho = -0.0794`**): spending more buys spectacle and distribution scale, not higher audience appreciation.

### Insight 3: Adventure & Action Dominate Aggregate Revenue; Animation Leads Per-Film Economics
- **Adventure** (`$164.84B` across `790` films) and **Action** (`$162.96B` across `1,154` films) generate the highest cumulative box-office totals under multi-genre bridge attribution.
- However, **Animation** achieves the highest per-film commercial efficiency: **`$276.50M` average valid revenue** and **`$198.09M` average profit** (`80.32%` profitability rate across `188` complete-financial animated films), outperforming Action (`$114.42M` avg profit) and Adventure (`$170.71M` avg profit).

### Insight 4: Prestige Genres (History, War, Documentary, Drama) Earn Top Ratings With Lower Commercial Scale
- Excluding ultra-small categories, **History** (`6.72` avg rating, `197` films), **War** (`6.71`, `144` films), **Documentary** (`6.66`, `103` rated films), and **Drama** (`6.45`, `2,275` rated films) lead audience quality rankings.
- By contrast, **Horror** has the lowest average rating among major genres (`5.69`, `513` rated films), yet achieves the **highest profitability hit rate (`81.93%`)** because of disciplined production costs (`$18.58M` average budget).

### Insight 5: Most Films Are Profitable on Reported Theatrical Runs (75.50%), With Skewed Returns
- Out of `3,229` films with complete budget and revenue data, **`2,438` (`75.50%`)** generated positive net profit (`$260.22B` aggregate profit; `$80.59M` mean profit).
- Returns are heavily right-skewed: **median profit is `$26.17M`** (less than one-third of the `$80.59M` mean), and **median ROI is `130.04%`**.

### Insight 6: Top 10 Profitable Movies Are Franchise Tentpoles & Landmark Event Cinema
- **James Cameron's *Avatar* (2009)** leads all films in both gross revenue (`$2.79B`) and net profit (`$2.55B`, ROI `1,076%`), followed by ***Titanic* (1997)** (`$1.65B` profit), ***Jurassic World* (2015)** (`$1.36B`), ***Furious 7* (2015)** (`$1.32B`), and ***The Avengers* (2012)** (`$1.30B`).
- Notably, ***Minions* (2015)** ranks #8 in profit (`$1.08B`) on a modest `$74M` budget—delivering a **`1,463.15%` ROI**, the highest ROI among all billion-dollar profit earners.

### Insight 7: Box-Office Revenue Surged in the 2000s–2010s, Peaking at $24.14B in 2012
- Total catalog revenue grew from `$16.96B` in the 1980s (`278` films) to `$61.30B` in the 1990s (`778` films), `$156.60B` in the 2000s (`2,048` films), and `$149.78B` across 2010–2017 (`1,446` films).
- Annual box office peaked in **2012 (`$24.14B`)** and **2014 (`$24.12B`)**, while average valid revenue per film continued rising to **`$198.10M` in 2016** alongside rising average budgets (`$55.27M` in 2016).

### Insight 8: Average Ratings Trended Slightly Downward as Volume Expanded
- Classic eras show higher sample averages (1950s: `7.09`, 1960s: `6.94`, 1970s: `6.77`) partly due to survivorship bias (only notable classics enter modern databases), whereas the high-volume 2000s (`6.11`, `2,048` films) and 2010s (`6.03`, `1,446` films) reflect broad commercial slates.

### Insight 9: Longer Runtimes Correlate Moderately With Higher Ratings
- Across `4,717` valid films, **runtime vs. TMDB rating** shows a statistically significant positive relationship (**Pearson `r = 0.3616`**, **Spearman `rho = 0.3858`**, `p < 1e-140`). Critically acclaimed epics (mean runtime of Top 10 rated films = `151.9` minutes vs. overall median `104.0` minutes) receive stronger scores than sub-95-minute releases.

### Insight 10: High Rating / Low Revenue "Hidden Gems" Prove Quality Is Not Automatic Box-Office Success
- Films such as ***Whiplash* (2014)** (`8.3` rating, `4,254` votes, `$13.09M` revenue), ***12 Angry Men* (1957)** (`8.2` rating, `$1.00M` revenue), ***Seven Samurai* (1954)** (`8.2` rating, `$0.27M` TMDB reported revenue), and ***Reservoir Dogs* (1992)** (`8.0` rating, `$14.66M` revenue) achieved elite critical acclaim despite limited theatrical grosses.

### Insight 11: Low-Rated Franchise Blockbusters Can Still Clear $800M–$1.1B+ Revenue
- Several franchise spectacles earned `$780M–$1.12B` despite ratings of `5.7–6.2`, including ***Transformers: Dark of the Moon* (`6.1` rating, `$1.12B` rev)**, ***Transformers: Age of Extinction* (`5.8` rating, `$1.09B` rev)**, ***The Secret Life of Pets* (`5.9` rating, `$876M` rev)**, and ***Batman v Superman* (`5.7` rating, `$873M` rev)**. IP recognition and global marketing insulate opening-weekend scale from lukewarm reviews.

### Insight 12: Cross-Platform Audience Consensus Is Strong Between TMDB and MovieLens (`r = 0.6684`)
- Across `3,535` matched films, TMDB ratings (`0–10`) and independent MovieLens user ratings (`0.5–5.0`) align strongly (**Pearson `r = 0.6684`**, **Spearman `rho = 0.6955`**), confirming that audience quality rankings (e.g., *The Shawshank Redemption* `8.5` TMDB / `4.43` MovieLens; *The Godfather* `8.4` / `4.29`) generalize across platforms.

---

## 2. Project Limitations

1. **Nominal USD (Not Inflation-Adjusted):** Box-office figures are nominal historical dollars; older classics like *Gone with the Wind* or *12 Angry Men* appear artificially small compared to 2010s releases.
2. **Unreported Marketing (P&A) Costs:** TMDB `budget` reflects production budgets only and excludes Prints & Advertising (often 50–100% of production budget) as well as theatrical exhibitor revenue splits (~45–50%). True studio net profit is lower than `revenue - budget`.
3. **Missing Financials (`32.77%` Incomplete):** `1,574` of `4,803` films lack budget, revenue, or both (`890` missing both, `537` missing revenue, `147` missing budget).
4. **Upstream Data Anomalies:** A handful of historical entries contain non-standard budget values in TMDB (e.g., *Modern Times* `budget = $1`, *Metropolis* `budget = $92.62M`).
5. **Partial 2016–2017 Coverage:** The TMDB 5000 snapshot ends early in 2017 (`104` films in 2016, `1` in 2017).

---

## 3. Strategic Recommendations for the Film Industry

1. **Balance Tentpole Risk With Low-Budget Genre Portfolios:** Studios should pair high-capital **Adventure/Animation** tentpoles (`$158M–$198M` avg profit) with disciplined **Horror/Thriller** slates (`81.93%` profitability rate in Horror on `$18.6M` avg budget) to stabilize portfolio cash flow.
2. **Invest in Audience Engagement & Release Footprint, Not Budget Inflation Alone:** Since vote count (`r = 0.7583`) tracks revenue stronger than rating (`r = 0.1806`), marketing teams should convert high-rating "Hidden Gems" (e.g., festival breakouts) via wider staggered theatrical rollouts and streaming/award-season campaigns.
3. **Prioritize Animated & Family Franchises for Risk-Adjusted ROI:** Animation combines high profitability (`80.32%`), strong audience scores (`6.34` avg), and merchandising longevity (*Frozen*, *Minions*).
4. **Monitor Early Audience Sentiment for Sequel Sustainability:** While IP carries weak-reviewed blockbusters once or twice, sustained franchise value (e.g., *The Dark Knight*, *Lord of the Rings*, *The Avengers*) depends on keeping audience ratings above `7.0`.
