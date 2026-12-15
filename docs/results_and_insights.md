# Results and Key Insights

## 1. Executive KPIs (Verified & Reconciled)

| KPI | Value | Denominator / Rule |
| :--- | ---: | :--- |
| **Total Movies Analyzed** | `4,803` | Unique TMDB `movie_id`s |
| **Average TMDB Rating** | `6.1718` | `4,741` films with `tmdb_vote_count > 0` |
| **Average MovieLens Rating** | `3.1791 / 5.0` | `3,535` matched films (`100,823` linked votes) |
| **Total Box-Office Revenue** | `$395,097,847,444` | Sum across all `4,803` unique films (`3,376` > $0) |
| **Average Valid Revenue** | `$117,031,352.92` | `3,376` films with `revenue > 0` |
| **Average Valid Budget** | `$37,042,837.63` | `3,766` films with `budget > 0` |
| **Total Net Profit** | `$260,220,306,821` | `3,229` films with complete financials (`budget > 0 & revenue > 0`) |
| **Average Net Profit** | `$80,588,512.49` | `3,229` complete-financial films (`median = $26.17M`) |
| **Profitability Hit Rate** | `75.50%` | `2,438` profitable vs. `791` unprofitable |

## 2. Top 10 Movies by Net Profit
1. *Avatar* (2009) — **`$2,550,965,087`** (`$2.79B` rev / `$237M` bud | `7.2` rating)
2. *Titanic* (1997) — **`$1,645,034,188`** (`$1.85B` rev / `$200M` bud | `7.5` rating)
3. *Jurassic World* (2015) — **`$1,363,528,810`** (`$1.51B` rev / `$150M` bud | `6.5` rating)
4. *Furious 7* (2015) — **`$1,316,249,360`** (`$1.51B` rev / `$190M` bud | `7.3` rating)
5. *The Avengers* (2012) — **`$1,299,557,910`** (`$1.52B` rev / `$220M` bud | `7.4` rating)
6. *Avengers: Age of Ultron* (2015) — **`$1,125,403,694`** (`$1.41B` rev / `$280M` bud | `7.3` rating)
7. *Frozen* (2013) — **`$1,124,219,009`** (`$1.27B` rev / `$150M` bud | `7.3` rating)
8. *Minions* (2015) — **`$1,082,730,962`** (`$1.16B` rev / `$74M` bud | `6.4` rating)
9. *The Lord of the Rings: The Return of the King* (2003) — **`$1,024,888,979`** (`$1.12B` rev / `$94M` bud | `8.1` rating)
10. *Iron Man 3* (2013) — **`$1,015,439,994`** (`$1.22B` rev / `$200M` bud | `6.8` rating)

For the full 12-point narrative analysis, outlier cohorts (*Whiplash*, *12 Angry Men* vs. *Transformers*, *Batman v Superman*), limitations, and industry recommendations, see [reports/insights_summary.md](../reports/insights_summary.md).
